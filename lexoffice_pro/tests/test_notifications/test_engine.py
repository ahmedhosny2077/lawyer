import pytest
from apps.notifications.models import NotificationTemplate, Notification
from apps.notifications.engine import SmartNotificationEngine


@pytest.mark.django_db
class TestNotificationEngine:
    def test_notify_without_template(self, admin_user):
        engine = SmartNotificationEngine()
        result = engine.notify(
            event_type='nonexistent_event',
            recipients=[admin_user],
            context={},
        )
        assert result == []

    def test_notify_creates_notification(self, admin_user):
        template = NotificationTemplate.objects.create(
            event_type='case_created',
            name='إشعار قضية جديدة',
            title_ar='قضية جديدة: {{ case_number }}',
            body_ar='تم إنشاء قضية جديدة برقم {{ case_number }}',
            channels=['in_app'],
            is_active=True,
        )
        engine = SmartNotificationEngine()
        result = engine.notify(
            event_type='case_created',
            recipients=[admin_user],
            context={'case_number': 'CASE-2026-0001'},
        )
        assert len(result) >= 1
        notif = Notification.objects.filter(recipient=admin_user).first()
        assert notif is not None
        assert 'CASE-2026-0001' in notif.title
