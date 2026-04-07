import json
from datetime import timedelta

from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import TemplateView
from django.views.generic.edit import CreateView, UpdateView

from .forms import CalendarEventForm
from .models import CalendarEvent
from .serializers import FullCalendarEventSerializer


class CalendarView(LoginRequiredMixin, TemplateView):
    template_name = 'calendar/index.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user

        cal_qs = CalendarEvent.objects.select_related('case', 'client', 'created_by').prefetch_related('attendees')
        if not user.is_superuser and not getattr(user, 'role', '') == 'admin':
            from django.db.models import Q
            cal_qs = cal_qs.filter(Q(created_by=user) | Q(attendees=user)).distinct()

        cal_events = FullCalendarEventSerializer(cal_qs, many=True).data

        from apps.sessions.models import CourtSession
        session_qs = CourtSession.objects.select_related('case', 'case__client', 'attending_lawyer', 'office_lawyer')
        session_events = []
        for s in session_qs:
            title_parts = []
            if s.session_type:
                title_parts.append(s.get_session_type_display())
            if s.case:
                title_parts.append(s.case.title or s.case.case_number)
            title = ' — '.join(title_parts) or 'جلسة'

            start_iso = None
            if s.scheduled_date:
                from datetime import datetime
                if s.scheduled_time:
                    dt = datetime.combine(s.scheduled_date, s.scheduled_time)
                    start_iso = timezone.make_aware(dt).isoformat() if timezone.is_naive(dt) else dt.isoformat()
                else:
                    start_iso = s.scheduled_date.isoformat()

            if not start_iso:
                continue

            session_events.append({
                'id': f'session-{s.pk}',
                'title': title,
                'start': start_iso,
                'end': None,
                'allDay': not bool(s.scheduled_time),
                'backgroundColor': '#ef4444',
                'borderColor': '#ef4444',
                'textColor': '#ffffff',
                'extendedProps': {
                    'event_type': 'session',
                    'description': s.notes or '',
                    'location': s.court_room or '',
                    'case_number': s.case.case_number if s.case else '',
                    'client_name': str(s.case.client) if s.case and s.case.client else '',
                },
            })

        all_events = list(cal_events) + session_events
        ctx['events_json'] = json.dumps(all_events, ensure_ascii=False)
        ctx['events_count'] = len(all_events)
        ctx['session_events_count'] = len(session_events)
        ctx['calendar_events_count'] = len(cal_events)
        return ctx


class EventCreateView(LoginRequiredMixin, CreateView):
    model = CalendarEvent
    form_class = CalendarEventForm
    template_name = 'calendar/event_form.html'
    success_url = reverse_lazy('calendar_app:calendar')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class EventUpdateView(LoginRequiredMixin, UpdateView):
    model = CalendarEvent
    form_class = CalendarEventForm
    template_name = 'calendar/event_form.html'
    success_url = reverse_lazy('calendar_app:calendar')

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or getattr(user, 'role', '') == 'admin':
            return CalendarEvent.objects.all()
        return CalendarEvent.objects.filter(created_by=user)
