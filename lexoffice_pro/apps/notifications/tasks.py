import logging
from datetime import datetime, timedelta
from datetime import time as time_cls

from celery import shared_task
from django.apps import apps
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.utils import timezone

from .engine import SmartNotificationEngine, process_due_notification
from .models import Notification, UserNotificationPreference

logger = logging.getLogger(__name__)


@shared_task(name='apps.notifications.tasks.process_scheduled_notifications')
def process_scheduled_notifications():
    """معالجة الإشعارات المجدولة والمستحقة الآن."""
    now = timezone.now()
    qs = Notification.objects.filter(
        status='pending',
    ).filter(Q(scheduled_at__isnull=True) | Q(scheduled_at__lte=now))
    for notif in qs.iterator(chunk_size=100):
        process_due_notification(notif)


@shared_task(name='apps.notifications.tasks.send_session_reminders')
def send_session_reminders():
    """إرسال تذكيرات الجلسات (7 أيام، 3، 1، ساعتان) واتساب للمحامي فقط."""
    OfficeSettings = apps.get_model('settings_app', 'OfficeSettings')
    office = OfficeSettings.objects.first()
    if office and not office.enable_session_reminders:
        logger.info('Session reminders disabled in OfficeSettings — skipping.')
        return

    CourtSession = apps.get_model('court_sessions', 'CourtSession')
    User = get_user_model()
    engine = SmartNotificationEngine()
    today = timezone.localdate()
    tz = timezone.get_current_timezone()

    sessions = CourtSession.objects.filter(
        scheduled_date__gte=today,
    ).exclude(result='cancelled').select_related(
        'case', 'case__lead_lawyer', 'case__client',
        'attending_lawyer', 'office_lawyer',
    )

    EVENT_LEVEL_MAP = {
        'session_reminder_7d': '7d',
        'session_reminder_3d': '3d',
        'session_reminder_1d': '1d',
        'session_reminder_2h': '2h',
    }

    def session_dt(session):
        t = session.scheduled_time or time_cls.min
        naive = datetime.combine(session.scheduled_date, t)
        if timezone.is_naive(naive):
            return timezone.make_aware(naive, tz)
        return naive

    for session in sessions.iterator(chunk_size=50):
        try:
            lawyer_users = []
            seen = set()
            if session.attending_lawyer_id:
                u = session.attending_lawyer
                if u.pk not in seen:
                    seen.add(u.pk)
                    lawyer_users.append(u)
            case = session.case
            if case and getattr(case, 'lead_lawyer_id', None):
                lead = case.lead_lawyer
                if lead and lead.pk not in seen:
                    seen.add(lead.pk)
                    lawyer_users.append(lead)
            if not lawyer_users:
                for u in User.objects.filter(is_active=True, role__in=['lawyer', 'admin'])[:5]:
                    if u.pk not in seen:
                        seen.add(u.pk)
                        lawyer_users.append(u)

            sd = session.scheduled_date
            days_ahead = (sd - today).days
            window_events = []
            if days_ahead == 7:
                window_events.append('session_reminder_7d')
            if days_ahead == 3:
                window_events.append('session_reminder_3d')
            if days_ahead == 1:
                window_events.append('session_reminder_1d')
            now = timezone.now()
            sdt = session_dt(session)
            delta_h = (sdt - now).total_seconds() / 3600
            if 1.5 <= delta_h <= 2.5:
                window_events.append('session_reminder_2h')

            if not window_events:
                continue

            ctx = {
                'case': getattr(case, 'title', '') or str(case),
                'session_date': str(sd),
                'court': session.court_name or '',
            }

            sent_levels = set(
                (session.reminder_sent_levels or '').split(',')
            ) - {''}

            for et in window_events:
                level = EVENT_LEVEL_MAP[et]

                for user in lawyer_users:
                    if Notification.objects.filter(
                        recipient=user,
                        entity_type='CourtSession',
                        entity_id=str(session.pk),
                        template__event_type=et,
                        created_at__date=today,
                    ).exists():
                        continue
                    engine.notify(
                        et,
                        user,
                        context=ctx,
                        entity_type='CourtSession',
                        entity_id=str(session.pk),
                        action_url=f'/sessions/{session.pk}/',
                    )

                if level not in sent_levels:
                    _send_session_whatsapp_reminder(session, days_ahead, level)
                    sent_levels.add(level)
                    session.reminder_sent_levels = ','.join(sorted(sent_levels))
                    session.reminder_sent = True
                    session.save(update_fields=['reminder_sent', 'reminder_sent_levels'])
        except Exception:
            logger.exception(
                'Error processing session reminder for session %s', session.pk,
            )


def _send_session_whatsapp_reminder(session, days_ahead, level):
    """إرسال تذكير واتساب للمحامي فقط (وليس العميل)."""
    try:
        OfficeSettings = apps.get_model('settings_app', 'OfficeSettings')
        office = OfficeSettings.objects.first()
        if not office or not office.whatsapp_enabled:
            return

        lawyer = session.office_lawyer
        phone = getattr(lawyer, 'phone', '') if lawyer else ''

        if not phone and session.attending_lawyer:
            lawyer = session.attending_lawyer
            phone = getattr(lawyer, 'phone', '') or ''

        if not phone and session.case and getattr(session.case, 'lead_lawyer', None):
            lawyer = session.case.lead_lawyer
            phone = getattr(lawyer, 'phone', '') or ''

        if not phone or not lawyer:
            logger.warning(
                'No lawyer phone for session %s (level=%s) — skipping WhatsApp',
                session.pk, level,
            )
            return

        case = session.case
        case_title = ''
        if case:
            case_title = case.title or getattr(case, 'case_number', '') or str(case)

        time_str = session.scheduled_time.strftime('%H:%M') if session.scheduled_time else '—'
        date_str = str(session.scheduled_date)
        court = session.court_name or '—'
        lawyer_name = (
            getattr(lawyer, 'name', '')
            or (lawyer.get_full_name() if hasattr(lawyer, 'get_full_name') else '')
            or getattr(lawyer, 'username', str(lawyer))
        )

        if days_ahead == 0:
            timing = 'اليوم'
        elif days_ahead == 1:
            timing = 'غداً'
        else:
            timing = f'بعد {days_ahead} أيام'

        level_labels = {'7d': 'قبل أسبوع', '3d': 'قبل 3 أيام', '1d': 'غداً', '2h': 'قبل ساعتين'}
        level_label = level_labels.get(level, timing)

        msg = (
            f'⚖️ تذكير بجلسة — {level_label}\n\n'
            f'مرحباً {lawyer_name}،\n\n'
            f'📋 القضية: {case_title}\n'
            f'📅 التاريخ: {date_str}\n'
            f'🕐 الوقت: {time_str}\n'
            f'🏛️ المحكمة: {court}\n'
        )

        if session.court_room:
            msg += f'🚪 القاعة: {session.court_room}\n'

        session_type = ''
        if session.session_type_ref:
            session_type = session.session_type_ref.name
        elif session.session_type:
            session_type = session.get_session_type_display()
        if session_type:
            msg += f'📌 نوع الجلسة: {session_type}\n'

        _office_name = office.office_name or 'LexOffice Pro'
        msg += (
            f'\n'
            f'يرجى الحضور في الموعد المحدد.\n\n'
            f'🏢 {_office_name}\n'
            f'{_office_name}'
        )

        from apps.settings_app.whatsapp_service import send_whatsapp
        send_whatsapp(phone, msg, background=True)

        logger.info(
            'WhatsApp session reminder [%s] sent to lawyer %s (%s) for session %s',
            level, lawyer_name, phone, session.pk,
        )

    except Exception:
        logger.exception('Failed to send WhatsApp session reminder [%s] for %s', level, session.pk)


@shared_task(name='apps.notifications.tasks.send_invoice_overdue_alerts')
def send_invoice_overdue_alerts():
    """تنبيهات الفواتير المتأخرة ومتأخرة 7 و30 يوماً."""
    Invoice = apps.get_model('invoices', 'Invoice')
    engine = SmartNotificationEngine()
    today = timezone.localdate()
    qs = Invoice.objects.filter(
        due_date__lt=today,
        status__in=['sent', 'partial', 'overdue'],
    ).select_related('created_by', 'client')
    for inv in qs.iterator(chunk_size=50):
        if inv.remaining_amount <= 0:
            continue
        days = (today - inv.due_date).days
        if days >= 30:
            et = 'invoice_overdue_30d'
        elif days >= 7:
            et = 'invoice_overdue_7d'
        else:
            et = 'invoice_overdue'
        user = inv.created_by
        if not user:
            continue
        if Notification.objects.filter(
            recipient=user,
            entity_type='Invoice',
            entity_id=str(inv.pk),
            template__event_type=et,
            created_at__date=today,
        ).exists():
            continue
        engine.notify(
            et,
            user,
            context={
                'invoice_number': inv.invoice_number,
                'client': str(inv.client),
                'days': days,
                'amount': str(inv.remaining_amount),
            },
            entity_type='Invoice',
            entity_id=str(inv.pk),
            action_url=f'/invoices/{inv.pk}/',
        )


@shared_task(name='apps.notifications.tasks.send_document_expiry_alerts')
def send_document_expiry_alerts():
    """تنبيهات انتهاء المستندات خلال 30 أو 7 أيام."""
    Document = apps.get_model('documents', 'Document')
    engine = SmartNotificationEngine()
    today = timezone.localdate()
    d30 = today + timedelta(days=30)
    d7 = today + timedelta(days=7)

    for doc in Document.objects.filter(expiry_date=d30).select_related('uploaded_by').iterator(chunk_size=50):
        user = doc.uploaded_by
        if not user:
            continue
        if not Notification.objects.filter(
            recipient=user,
            entity_type='Document',
            entity_id=str(doc.pk),
            template__event_type='document_expiry_30d',
            created_at__date=today,
        ).exists():
            engine.notify(
                'document_expiry_30d',
                user,
                context={'title': doc.title, 'expiry_date': str(doc.expiry_date)},
                entity_type='Document',
                entity_id=str(doc.pk),
                action_url=f'/documents/{doc.pk}/',
            )

    for doc in Document.objects.filter(expiry_date=d7).select_related('uploaded_by').iterator(chunk_size=50):
        user = doc.uploaded_by
        if not user:
            continue
        if not Notification.objects.filter(
            recipient=user,
            entity_type='Document',
            entity_id=str(doc.pk),
            template__event_type='document_expiry_7d',
            created_at__date=today,
        ).exists():
            engine.notify(
                'document_expiry_7d',
                user,
                context={'title': doc.title, 'expiry_date': str(doc.expiry_date)},
                entity_type='Document',
                entity_id=str(doc.pk),
                action_url=f'/documents/{doc.pk}/',
            )


@shared_task(name='apps.notifications.tasks.retry_failed_notifications')
def retry_failed_notifications():
    """إعادة محاولة الإشعارات الفاشلة."""
    engine = SmartNotificationEngine()
    max_retries = 5
    qs = Notification.objects.filter(status='failed', retry_count__lt=max_retries)
    for notif in qs.iterator(chunk_size=50):
        notif.retry_count += 1
        notif.status = 'pending'
        notif.error_message = ''
        notif.save(update_fields=['retry_count', 'status', 'error_message'])
        engine._dispatch(notif, [notif.channel])


@shared_task(name='apps.notifications.tasks.send_daily_digest')
def send_daily_digest():
    """إرسال الملخص اليومي للمستخدمين الذين فعّلوه."""
    from django.core.mail import send_mail

    now = timezone.localtime()
    current_time = now.time()
    prefs = UserNotificationPreference.objects.filter(digest_enabled=True).select_related('user')
    for pref in prefs.iterator(chunk_size=50):
        if pref.digest_time:
            t = pref.digest_time
            diff_min = abs((current_time.hour * 60 + current_time.minute) - (t.hour * 60 + t.minute))
            if diff_min > 30:
                continue
        user = pref.user
        if not getattr(user, 'email', None):
            continue
        since = timezone.now() - timedelta(days=1)
        items = Notification.objects.filter(recipient=user, created_at__gte=since).order_by('-created_at')[:50]
        if not items:
            continue
        lines = [f'- {n.title}' for n in items]
        from apps.settings_app.models import OfficeSettings
        _oname = OfficeSettings.get_solo().office_name or 'LexOffice Pro'
        body = '\n'.join(lines) + f'\n\n{_oname}'
        subject = f'ملخص الإشعارات اليومي — {_oname}'
        send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=True,
        )
