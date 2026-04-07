from django.contrib import admin

from .models import Notification, NotificationLog, NotificationTemplate, UserNotificationPreference


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'event_type', 'priority', 'is_active', 'is_customizable', 'updated_at')
    list_filter = ('is_active', 'priority', 'event_type')
    search_fields = ('name', 'event_type', 'title_ar', 'title_en')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'recipient', 'channel', 'status', 'scheduled_at', 'created_at')
    list_filter = ('channel', 'status', 'created_at')
    search_fields = ('title', 'body', 'recipient__email', 'recipient__username')
    raw_id_fields = ('recipient', 'template')
    readonly_fields = ('created_at', 'sent_at', 'read_at')


@admin.register(UserNotificationPreference)
class UserNotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ('user', 'language', 'digest_enabled', 'quiet_hours_enabled', 'updated_at')
    list_filter = ('digest_enabled', 'quiet_hours_enabled', 'language')
    raw_id_fields = ('user',)
    search_fields = ('user__email', 'user__username')


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ('notification', 'action', 'timestamp')
    list_filter = ('action', 'timestamp')
    search_fields = ('action', 'error')
    raw_id_fields = ('notification',)
