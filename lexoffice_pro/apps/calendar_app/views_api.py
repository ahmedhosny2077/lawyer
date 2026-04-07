from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import CalendarEvent
from .serializers import FullCalendarEventSerializer
from .utils import events_overlapping_range


def _parse_boundary(value):
    if not value:
        return None
    dt = parse_datetime(value.replace('Z', '+00:00'))
    if dt is None:
        return None
    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt, timezone.utc)
    return dt


class FullCalendarEventsAPIView(APIView):
    """
    GET ?start=ISO&end=ISO — JSON array of FullCalendar event objects.
    """
    module_code = 'calendar'

    def get(self, request):
        range_start = _parse_boundary(request.query_params.get('start'))
        range_end = _parse_boundary(request.query_params.get('end'))
        qs = CalendarEvent.objects.select_related('case', 'client', 'created_by').prefetch_related(
            'attendees'
        )
        if not request.user.is_superuser and not getattr(request.user, 'is_staff', False):
            from django.db.models import Q
            qs = qs.filter(Q(created_by=request.user) | Q(attendees=request.user)).distinct()
        if range_start and range_end:
            qs = events_overlapping_range(qs, range_start, range_end)
        qs = qs.order_by('start_datetime')
        data = FullCalendarEventSerializer(qs, many=True).data
        return Response(data)
