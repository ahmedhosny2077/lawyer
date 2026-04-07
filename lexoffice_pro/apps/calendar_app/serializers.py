from rest_framework import serializers
from django.utils import timezone as dj_tz

from .models import CalendarEvent
from .utils import default_event_colors


def timezone_local_date(dt):
    if dt is None:
        return None
    if dj_tz.is_aware(dt):
        return dj_tz.localtime(dt).date().isoformat()
    return dt.date().isoformat()


class CalendarEventSerializer(serializers.ModelSerializer):
    """Standard CRUD representation."""

    event_type_display = serializers.CharField(source='get_event_type_display', read_only=True)

    class Meta:
        model = CalendarEvent
        fields = [
            'id',
            'title',
            'event_type',
            'event_type_display',
            'start_datetime',
            'end_datetime',
            'all_day',
            'description',
            'location',
            'case',
            'client',
            'color',
            'created_by',
            'attendees',
            'is_recurring',
            'recurrence_rule',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']


class FullCalendarEventSerializer(serializers.ModelSerializer):
    """
    FullCalendar.js event object: id, title, start, end, allDay, backgroundColor, extendedProps.
    """

    class Meta:
        model = CalendarEvent
        fields = [
            'id',
            'title',
            'start_datetime',
            'end_datetime',
            'all_day',
            'color',
            'event_type',
            'description',
            'location',
            'case',
            'client',
        ]

    def to_representation(self, instance):
        color = instance.color or default_event_colors(instance.event_type)
        start = instance.start_datetime
        end = instance.end_datetime

        if instance.all_day:
            start_s = timezone_local_date(start)
            end_s = timezone_local_date(end) if end else start_s
            # FullCalendar exclusive end for all-day: often next day; keep same day as end if no end
            fc = {
                'id': str(instance.id),
                'title': instance.title,
                'start': start_s,
                'end': end_s,
                'allDay': True,
            }
        else:
            fc = {
                'id': str(instance.id),
                'title': instance.title,
                'start': start.isoformat() if start else None,
                'end': end.isoformat() if end else None,
                'allDay': False,
            }

        fc['backgroundColor'] = color
        fc['borderColor'] = color
        fc['textColor'] = '#ffffff'
        fc['extendedProps'] = {
            'event_type': instance.event_type,
            'event_type_display': instance.get_event_type_display(),
            'description': instance.description,
            'location': instance.location,
            'case_id': str(instance.case_id) if instance.case_id else None,
            'client_id': str(instance.client_id) if instance.client_id else None,
            'case_number': instance.case.case_number if instance.case else '',
            'client_name': str(instance.client) if instance.client else '',
            'edit_url': f'/calendar/events/{instance.pk}/edit/',
        }
        return fc
