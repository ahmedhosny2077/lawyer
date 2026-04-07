from rest_framework import serializers

from .models import Notification, UserNotificationPreference


class NotificationSerializer(serializers.ModelSerializer):
    template_event_type = serializers.CharField(source='template.event_type', read_only=True, allow_null=True)

    class Meta:
        model = Notification
        fields = [
            'id',
            'template',
            'template_event_type',
            'title',
            'body',
            'channel',
            'status',
            'entity_type',
            'entity_id',
            'action_url',
            'icon',
            'color',
            'scheduled_at',
            'sent_at',
            'read_at',
            'extra_data',
            'error_message',
            'retry_count',
            'created_at',
        ]
        read_only_fields = fields


class UserNotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserNotificationPreference
        fields = [
            'in_app_enabled',
            'email_enabled',
            'sms_enabled',
            'whatsapp_enabled',
            'push_enabled',
            'quiet_hours_enabled',
            'quiet_start',
            'quiet_end',
            'event_preferences',
            'digest_enabled',
            'digest_time',
            'language',
            'updated_at',
        ]
        read_only_fields = ['updated_at']
