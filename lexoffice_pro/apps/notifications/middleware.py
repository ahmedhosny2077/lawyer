"""
Lightweight middleware that runs scheduled notification tasks
without requiring Celery / Redis.

On each request (throttled to once per interval), it spawns a
background thread that executes the reminder tasks. This is a
practical approach for single-server / development deployments
on Windows where Celery Beat is not running.
"""
import logging
import threading
import time

from django.utils import timezone

logger = logging.getLogger(__name__)

_lock = threading.Lock()
_last_run = {}

TASK_INTERVALS = {
    'session_reminders': 30 * 60,      # every 30 minutes
    'scheduled_notifications': 60,      # every 60 seconds
    'invoice_overdue': 6 * 3600,        # every 6 hours
    'document_expiry': 6 * 3600,        # every 6 hours
    'retry_failed': 30 * 60,            # every 30 minutes
}


def _should_run(task_name):
    now = time.time()
    interval = TASK_INTERVALS.get(task_name, 3600)
    last = _last_run.get(task_name, 0)
    if now - last >= interval:
        _last_run[task_name] = now
        return True
    return False


def _run_tasks():
    try:
        if _should_run('scheduled_notifications'):
            from apps.notifications.tasks import process_scheduled_notifications
            process_scheduled_notifications()

        if _should_run('session_reminders'):
            from apps.notifications.tasks import send_session_reminders
            send_session_reminders()

        if _should_run('invoice_overdue'):
            from apps.notifications.tasks import send_invoice_overdue_alerts
            send_invoice_overdue_alerts()

        if _should_run('document_expiry'):
            from apps.notifications.tasks import send_document_expiry_alerts
            send_document_expiry_alerts()

        if _should_run('retry_failed'):
            from apps.notifications.tasks import retry_failed_notifications
            retry_failed_notifications()

    except Exception:
        logger.exception('Error in notification middleware background tasks')


class AutoNotificationMiddleware:
    """
    Runs notification tasks in a background thread on each request,
    throttled by the intervals defined in TASK_INTERVALS.
    """

    _running = False

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated if hasattr(request, 'user') else False:
            if _lock.acquire(blocking=False):
                try:
                    if not AutoNotificationMiddleware._running:
                        AutoNotificationMiddleware._running = True
                        t = threading.Thread(target=self._safe_run, daemon=True)
                        t.start()
                finally:
                    _lock.release()

        return self.get_response(request)

    @staticmethod
    def _safe_run():
        try:
            _run_tasks()
        except Exception:
            logger.exception('AutoNotificationMiddleware background error')
        finally:
            AutoNotificationMiddleware._running = False
