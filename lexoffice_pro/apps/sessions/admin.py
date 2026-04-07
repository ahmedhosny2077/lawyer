from django.contrib import admin

from .models import CourtSession


@admin.register(CourtSession)
class CourtSessionAdmin(admin.ModelAdmin):
    list_display = (
        'session_number',
        'scheduled_date',
        'scheduled_time',
        'session_type',
        'case',
        'court_name',
        'result',
        'office_lawyer',
        'attending_lawyer',
        'reminder_sent',
        'reminder_sent_levels',
    )
    list_filter = ('session_type', 'result', 'reminder_sent', 'scheduled_date')
    search_fields = ('court_name', 'judge_name', 'notes', 'case__case_number', 'case__court_case_number')
    raw_id_fields = ('case', 'attending_lawyer', 'office_lawyer')
    date_hierarchy = 'scheduled_date'
    ordering = ('scheduled_date', 'scheduled_time')
