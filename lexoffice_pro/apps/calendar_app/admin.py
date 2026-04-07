from django.contrib import admin

from .models import CalendarEvent, Holiday, Reminder


class ReminderInline(admin.TabularInline):
    model = Reminder
    extra = 0


@admin.register(CalendarEvent)
class CalendarEventAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_type', 'start_datetime', 'end_datetime', 'all_day', 'created_by', 'case')
    list_filter = ('event_type', 'all_day', 'is_recurring')
    search_fields = ('title', 'description', 'location')
    raw_id_fields = ('case', 'client', 'created_by')
    filter_horizontal = ('attendees',)
    inlines = [ReminderInline]
    date_hierarchy = 'start_datetime'


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ('event', 'remind_at', 'remind_before_minutes', 'is_sent')
    list_filter = ('is_sent',)
    raw_id_fields = ('event',)


@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display = ('name', 'date', 'is_recurring_yearly')
    list_filter = ('is_recurring_yearly',)
    date_hierarchy = 'date'
