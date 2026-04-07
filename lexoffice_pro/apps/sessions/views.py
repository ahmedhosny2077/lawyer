import datetime

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView

from apps.accounts.mixins import ModulePermissionMixin

from .forms import CourtSessionForm
from .models import CourtSession


class SessionListView(LoginRequiredMixin, ModulePermissionMixin, ListView):
    module_code = 'sessions'
    required_action = 'view'
    model = CourtSession
    template_name = 'sessions/list.html'
    context_object_name = 'sessions'
    paginate_by = 25

    def get_queryset(self):
        qs = CourtSession.objects.select_related('case', 'attending_lawyer', 'office_lawyer').order_by(
            '-scheduled_date', '-scheduled_time'
        )
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(case__title__icontains=q)
                | Q(case__case_number__icontains=q)
                | Q(case__court_auto_number__icontains=q)
                | Q(case__court_case_number__icontains=q)
                | Q(case__opponent_name__icontains=q)
                | Q(case__client__first_name__icontains=q)
                | Q(case__client__last_name__icontains=q)
                | Q(case__client__phone__icontains=q)
                | Q(case__client__whatsapp__icontains=q)
                | Q(court_name__icontains=q)
                | Q(judge_name__icontains=q)
            )
        date_from = self.request.GET.get('date_from')
        if date_from:
            qs = qs.filter(scheduled_date__gte=date_from)
        date_to = self.request.GET.get('date_to')
        if date_to:
            qs = qs.filter(scheduled_date__lte=date_to)
        session_type = self.request.GET.get('session_type')
        if session_type:
            qs = qs.filter(session_type=session_type)
        result = self.request.GET.get('result')
        if result:
            qs = qs.filter(result=result)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from django.db.models import Count, Value
        from django.db.models.functions import Coalesce
        today = timezone.now().date()
        end_of_week = today + datetime.timedelta(days=(6 - today.weekday()))
        stats = CourtSession.objects.aggregate(
            total_sessions=Count('id'),
            today_sessions=Count('id', filter=Q(scheduled_date=today)),
            week_sessions=Count('id', filter=Q(scheduled_date__gte=today, scheduled_date__lte=end_of_week)),
            postponed_sessions=Count('id', filter=Q(result='postponed')),
        )
        context.update(stats)
        return context


class TodaySessionsView(LoginRequiredMixin, ModulePermissionMixin, ListView):
    module_code = 'sessions'
    required_action = 'view'
    model = CourtSession
    template_name = 'sessions/today.html'
    context_object_name = 'sessions'

    def get_queryset(self):
        today = timezone.now().date()
        return (
            CourtSession.objects.filter(scheduled_date=today)
            .select_related('case', 'attending_lawyer', 'office_lawyer')
            .order_by('scheduled_time', 'scheduled_date')
        )


class SessionDetailView(LoginRequiredMixin, ModulePermissionMixin, DetailView):
    module_code = 'sessions'
    required_action = 'view'
    model = CourtSession
    template_name = 'sessions/detail.html'
    context_object_name = 'session'

    def get_queryset(self):
        return CourtSession.objects.select_related('case', 'attending_lawyer', 'office_lawyer')


class SessionCreateView(LoginRequiredMixin, ModulePermissionMixin, CreateView):
    module_code = 'sessions'
    required_action = 'create'
    model = CourtSession
    form_class = CourtSessionForm
    template_name = 'sessions/create.html'
    success_url = reverse_lazy('sessions:list')

    def form_valid(self, form):
        form.instance.reminder_sent = False
        form.instance.reminder_sent_levels = ''
        response = super().form_valid(form)
        _notify_lawyer_new_session(self.object)
        return response


class SessionUpdateView(LoginRequiredMixin, ModulePermissionMixin, UpdateView):
    module_code = 'sessions'
    required_action = 'edit'
    model = CourtSession
    form_class = CourtSessionForm
    template_name = 'sessions/edit.html'
    success_url = reverse_lazy('sessions:list')

    def get_queryset(self):
        return CourtSession.objects.select_related('case', 'attending_lawyer', 'office_lawyer')

    def form_valid(self, form):
        old = CourtSession.objects.filter(pk=self.object.pk).values(
            'scheduled_date', 'attending_lawyer_id', 'office_lawyer_id',
        ).first()
        changed_date = old and form.instance.scheduled_date != old['scheduled_date']
        changed_lawyer = old and (
            form.instance.office_lawyer_id != old['office_lawyer_id']
            or form.instance.attending_lawyer_id != old['attending_lawyer_id']
        )
        if changed_date or changed_lawyer:
            form.instance.reminder_sent = False
            form.instance.reminder_sent_levels = ''
        response = super().form_valid(form)
        if changed_lawyer and (form.instance.office_lawyer_id or form.instance.attending_lawyer_id):
            _notify_lawyer_new_session(self.object)
        return response


class SessionPostponeView(LoginRequiredMixin, ModulePermissionMixin, View):
    """Mark a session as postponed and create the next session automatically."""
    module_code = 'sessions'
    required_action = 'edit'

    def post(self, request, pk):
        session = get_object_or_404(CourtSession, pk=pk)
        next_date = request.POST.get('next_date', '').strip()
        next_time = request.POST.get('next_time', '').strip() or None
        postpone_reason = request.POST.get('postpone_reason', '').strip()

        if not next_date:
            messages.error(request, 'يجب تحديد تاريخ الجلسة القادمة')
            return redirect('cases:detail', pk=session.case_id)

        session.result = 'postponed'
        session.next_session_date = next_date
        if postpone_reason:
            session.notes = (session.notes + '\n' if session.notes else '') + f'سبب التأجيل: {postpone_reason}'
        session.save()

        new_session = CourtSession.objects.create(
            case=session.case,
            session_type=session.session_type,
            session_type_ref=session.session_type_ref,
            scheduled_date=next_date,
            scheduled_time=next_time or session.scheduled_time,
            court_name=session.court_name,
            court_room=session.court_room,
            judge_name=session.judge_name,
            attending_lawyer=session.attending_lawyer,
            office_lawyer=session.office_lawyer,
            reminder_days_before=session.reminder_days_before,
        )

        case = session.case
        case.next_session_date = next_date
        case.save(update_fields=['next_session_date'])

        _notify_lawyer_new_session(new_session, postponed=True)
        messages.success(request, f'تم تأجيل الجلسة وإنشاء جلسة جديدة بتاريخ {next_date}')

        redirect_to = request.POST.get('redirect_to', '')
        if redirect_to == 'case':
            return redirect('cases:detail', pk=session.case_id)
        return redirect('sessions:detail', pk=new_session.pk)


class ClientCasesForSessionView(LoginRequiredMixin, ModulePermissionMixin, View):
    """Return cases for a client as JSON for session creation."""
    module_code = 'sessions'
    required_action = 'view'

    def get(self, request, *args, **kwargs):
        client_id = request.GET.get('client_id', '').strip()
        if not client_id:
            return JsonResponse({'cases': []})
        from django.db.models import Count, Max
        from apps.cases.models import Case
        cases = (
            Case.objects
            .filter(client_id=client_id)
            .annotate(
                sessions_count=Count('court_sessions'),
                last_session_number=Max('court_sessions__session_number'),
            )
            .values('id', 'title', 'case_number', 'court_name', 'judge_name',
                    'sessions_count', 'last_session_number', 'office_lawyer_id')
        )
        return JsonResponse({'cases': list(cases)})


class SessionQuickAddView(LoginRequiredMixin, ModulePermissionMixin, View):
    """Quick-add a session from the case detail page via AJAX or form POST."""
    module_code = 'sessions'
    required_action = 'create'

    def post(self, request):
        from apps.cases.models import Case

        case_id = request.POST.get('case_id')
        case = get_object_or_404(Case, pk=case_id)
        session_date = request.POST.get('session_date', '').strip()
        session_time = request.POST.get('session_time', '').strip() or None
        session_type = request.POST.get('session_type', '').strip()
        court_name = request.POST.get('court_name', '').strip() or case.court_name
        notes = request.POST.get('notes', '').strip()

        if not session_date:
            messages.error(request, 'يجب تحديد تاريخ الجلسة')
            return redirect('cases:detail', pk=case_id)

        new_session = CourtSession.objects.create(
            case=case,
            session_type=session_type or 'hearing',
            scheduled_date=session_date,
            scheduled_time=session_time,
            court_name=court_name,
            judge_name=case.judge_name,
            office_lawyer=case.office_lawyer,
            notes=notes,
        )

        case.next_session_date = session_date
        case.save(update_fields=['next_session_date'])

        _notify_lawyer_new_session(new_session)
        messages.success(request, f'تم إضافة جلسة بتاريخ {session_date}')
        return redirect('cases:detail', pk=case_id)


# ── WhatsApp notification helper ──────────────────────────────────────

import logging
import threading

_logger = logging.getLogger(__name__)


def _notify_lawyer_new_session(session, postponed=False):
    """Send WhatsApp notification to the attending lawyer when a session is created."""
    t = threading.Thread(
        target=_do_notify_lawyer,
        args=(session.pk, postponed),
        daemon=True,
    )
    t.start()


def _do_notify_lawyer(session_pk, postponed):
    try:
        from apps.settings_app.models import OfficeSettings
        from apps.settings_app.whatsapp_service import send_whatsapp

        office = OfficeSettings.objects.first()
        if not office or not office.whatsapp_enabled:
            return

        session = CourtSession.objects.select_related(
            'case', 'attending_lawyer', 'office_lawyer', 'session_type_ref',
        ).get(pk=session_pk)

        # Prefer office_lawyer (from settings, has phone) over attending_lawyer (User)
        phone = ''
        lawyer_name = ''
        if session.office_lawyer:
            phone = session.office_lawyer.phone or ''
            lawyer_name = session.office_lawyer.name
        elif session.attending_lawyer:
            phone = getattr(session.attending_lawyer, 'phone', '') or ''
            lawyer_name = session.attending_lawyer.get_full_name() or session.attending_lawyer.username

        if not phone:
            return

        case = session.case
        case_title = ''
        if case:
            case_title = case.title or getattr(case, 'case_number', '') or str(case)

        time_str = session.scheduled_time.strftime('%H:%M') if session.scheduled_time else '—'
        date_str = str(session.scheduled_date)
        court = session.court_name or '—'

        if postponed:
            header = '⚖️ تم تأجيل جلسة وإنشاء جلسة جديدة'
        else:
            header = '⚖️ تم تعيينك لحضور جلسة جديدة'

        session_num = ''
        if session.session_number:
            session_num = f'🔢 رقم الجلسة: {session.session_number}\n'

        msg = (
            f'{header}\n\n'
            f'مرحباً {lawyer_name}،\n\n'
            f'📋 القضية: {case_title}\n'
            f'{session_num}'
            f'📅 التاريخ: {date_str}\n'
            f'🕐 الوقت: {time_str}\n'
            f'🏛️ المحكمة: {court}\n'
        )

        if session.court_room:
            msg += f'🚪 القاعة: {session.court_room}\n'

        session_type = ''
        if session.session_type_ref:
            session_type = session.session_type_ref.name
        elif session.session_type:
            session_type = session.get_session_type_display()
        if session_type:
            msg += f'📌 نوع الجلسة: {session_type}\n'

        _office_name = office.office_name or 'LexOffice Pro'
        msg += (
            f'\n'
            f'يرجى الحضور في الموعد المحدد.\n\n'
            f'🏢 {_office_name}\n'
            f'{_office_name}'
        )

        send_whatsapp(phone, msg, background=False)
        _logger.info('WhatsApp new session notification sent to %s for session %s', phone, session_pk)

    except Exception:
        _logger.exception('Failed to send WhatsApp new session notification for %s', session_pk)
