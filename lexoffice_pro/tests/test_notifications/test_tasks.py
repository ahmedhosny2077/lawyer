import pytest


@pytest.mark.django_db
class TestNotificationTasks:
    def test_process_scheduled_notifications(self):
        from apps.notifications.tasks import process_scheduled_notifications
        result = process_scheduled_notifications()
        assert result is None

    def test_retry_failed_notifications(self):
        from apps.notifications.tasks import retry_failed_notifications
        result = retry_failed_notifications()
        assert result is None
