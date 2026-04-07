"""
Management command to send session reminders via WhatsApp.
Can be run via cron / Task Scheduler as an alternative to Celery Beat:

    python manage.py send_session_reminders

Recommended schedule: every 30 minutes (or at least once daily in the morning).
"""
import sys
import io

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Send upcoming session reminders via WhatsApp'

    def handle(self, *args, **options):
        if sys.platform == 'win32':
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

        from apps.notifications.tasks import send_session_reminders

        self.stdout.write('Sending session reminders...')
        send_session_reminders()
        self.stdout.write(self.style.SUCCESS('Done.'))
