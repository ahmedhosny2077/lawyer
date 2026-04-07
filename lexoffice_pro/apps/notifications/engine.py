import json
import logging
import urllib.error
import urllib.request
from datetime import datetime, timedelta

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.conf import settings
from django.core.mail import send_mail
from django.template import Context, Template
from django.utils import timezone

from .models import Notification, NotificationLog, NotificationTemplate, UserNotificationPreference

logger = logging.getLogger(__name__)


class SmartNotificationEngine:
    """محرك الإشعارات الذكي — يحل القنوات، يحترم التفضيلات وساعات الهدوء، ويرسل عبر كل قناة."""

    CHANNEL_FLAG_MAP = {
        'in_app': 'in_app_enabled',
        'email': 'email_enabled',
        'sms': 'sms_enabled',
        'whatsapp': 'whatsapp_enabled',
        'push': 'push_enabled',
    }

    ICON_COLOR_BY_EVENT = {
        'case_created': ('briefcase', 'blue'),
        'case_status_changed': ('refresh', 'amber'),
        'case_assigned': ('user-plus', 'indigo'),
        'case_deadline': ('clock', 'red'),
        'session_reminder_7d': ('calendar', 'teal'),
        'session_reminder_3d': ('calendar', 'teal'),
        'session_reminder_1d': ('calendar', 'orange'),
        'session_reminder_2h': ('calendar', 'red'),
        'session_result_entered': ('check-circle', 'green'),
        'invoice_created': ('file-text', 'slate'),
        'invoice_sent': ('send', 'blue'),
        'invoice_overdue': ('alert-circle', 'orange'),
        'invoice_overdue_7d': ('alert-triangle', 'red'),
        'invoice_overdue_30d': ('alert-octagon', 'red'),
        'payment_received': ('dollar-sign', 'green'),
        'document_uploaded': ('upload', 'blue'),
        'document_expiry_30d': ('file-warning', 'amber'),
        'document_expiry_7d': ('file-warning', 'red'),
        'client_created': ('user-plus', 'green'),
        'client_birthday': ('gift', 'pink'),
        'task_assigned': ('clipboard', 'indigo'),
        'task_due_soon': ('bell', 'amber'),
        'task_overdue': ('bell-off', 'red'),
        'system_backup': ('database', 'slate'),
        'system_alert': ('shield-alert', 'red'),
        'login_new_device': ('smartphone', 'purple'),
    }

    def notify(
        self,
        event_type,
        recipient,
        context=None,
        entity_type='',
        entity_id='',
        action_url='',
        schedule_at=None,
        extra_channels=None,
    ):
        context = context or {}
        extra_channels = extra_channels or []
        template = (
            NotificationTemplate.objects.filter(event_type=event_type, is_active=True)
            .order_by('-updated_at')
            .first()
        )
        if not template:
            logger.warning('No active template for event_type=%s', event_type)
            return []

        prefs = self._get_preferences(recipient)
        lang = prefs.language or 'ar'
        title_field = 'title_ar' if lang == 'ar' else 'title_en'
        body_field = 'body_ar' if lang == 'ar' else 'body_en'
        title = template.render(title_field, context)
        body = template.render(body_field, context)
        icon, color = self._get_icon_color(event_type)

        channels = self._resolve_channels(template, recipient, extra_channels)
        if not channels:
            return []

        now = timezone.now()
        if schedule_at is None and self._is_quiet_time(recipient, now):
            schedule_at = self._next_active_time(recipient, now)

        created = []
        for channel in channels:
            n = Notification.objects.create(
                template=template,
                recipient=recipient,
                title=title[:500],
                body=body,
                channel=channel,
                status='pending',
                entity_type=entity_type or '',
                entity_id=str(entity_id) if entity_id is not None else '',
                action_url=action_url or '',
                icon=icon,
                color=color,
                scheduled_at=schedule_at,
                extra_data=context if isinstance(context, dict) else {},
            )
            created.append(n)
            if schedule_at is None or schedule_at <= now:
                self._dispatch(n, [channel])
        return created

    def _resolve_channels(self, template, recipient, extra_channels):
        base = list(template.channels or [])
        for ch in extra_channels:
            if ch not in base:
                base.append(ch)
        prefs = self._get_preferences(recipient)
        event_prefs = prefs.event_preferences or {}
        event_key = template.event_type
        if isinstance(event_prefs, dict) and event_key in event_prefs:
            ev = event_prefs[event_key]
            if isinstance(ev, dict) and 'channels' in ev:
                base = list(ev['channels'])

        resolved = []
        for ch in base:
            if ch not in dict(Notification.CHANNEL_CHOICES):
                continue
            flag = self.CHANNEL_FLAG_MAP.get(ch)
            if flag and not getattr(prefs, flag, True):
                continue
            resolved.append(ch)
        return resolved

    def _get_preferences(self, user):
        pref, _ = UserNotificationPreference.objects.get_or_create(
            user=user,
            defaults={
                'in_app_enabled': True,
                'email_enabled': True,
                'sms_enabled': False,
                'whatsapp_enabled': False,
                'push_enabled': True,
                'language': 'ar',
            },
        )
        return pref

    def _is_quiet_time(self, user, at=None):
        at = at or timezone.now()
        pref = self._get_preferences(user)
        if not pref.quiet_hours_enabled or not pref.quiet_start or not pref.quiet_end:
            return False
        t = timezone.localtime(at).time()
        start, end = pref.quiet_start, pref.quiet_end
        if start == end:
            return False
        if start < end:
            return start <= t < end
        return t >= start or t < end

    def _next_active_time(self, user, at=None):
        at = at or timezone.now()
        pref = self._get_preferences(user)
        if not pref.quiet_end:
            return at + timedelta(hours=1)
        local = timezone.localtime(at)
        end = pref.quiet_end
        candidate = datetime.combine(local.date(), end, tzinfo=local.tzinfo)
        if candidate <= local:
            candidate = datetime.combine(local.date() + timedelta(days=1), end, tzinfo=local.tzinfo)
        return candidate

    def _get_icon_color(self, event_type):
        return self.ICON_COLOR_BY_EVENT.get(event_type, ('bell', 'gray'))

    def _dispatch(self, notification, channels):
        for channel in channels:
            if notification.channel != channel:
                continue
            try:
                if channel == 'in_app':
                    self._send_in_app(notification)
                elif channel == 'email':
                    self._send_email(notification)
                elif channel == 'sms':
                    self._send_sms(notification)
                elif channel == 'whatsapp':
                    self._send_whatsapp(notification)
                elif channel == 'push':
                    self._send_push(notification)
            except Exception as exc:
                logger.exception('Dispatch failed for %s: %s', notification.id, exc)
                notification.status = 'failed'
                notification.error_message = str(exc)
                notification.save(update_fields=['status', 'error_message'])
                NotificationLog.objects.create(
                    notification=notification,
                    action='failed',
                    error=str(exc),
                )

    def _send_in_app(self, notification):
        layer = get_channel_layer()
        if not layer:
            notification.status = 'sent'
            notification.sent_at = timezone.now()
            notification.save(update_fields=['status', 'sent_at'])
            NotificationLog.objects.create(notification=notification, action='in_app_skipped', error='')
            return
        payload = {
            'id': str(notification.id),
            'title': notification.title,
            'body': notification.body,
            'channel': notification.channel,
            'entity_type': notification.entity_type,
            'entity_id': notification.entity_id,
            'action_url': notification.action_url,
            'icon': notification.icon,
            'color': notification.color,
        }
        async_to_sync(layer.group_send)(
            f'user_notifications_{notification.recipient_id}',
            {'type': 'notification.message', 'payload': payload},
        )
        notification.status = 'delivered'
        notification.sent_at = timezone.now()
        notification.save(update_fields=['status', 'sent_at'])
        NotificationLog.objects.create(
            notification=notification,
            action='in_app_sent',
            provider_response={'group': f'user_notifications_{notification.recipient_id}'},
        )

    def _send_email(self, notification):
        user = notification.recipient
        to = getattr(user, 'email', None) or ''
        if not to:
            raise ValueError('لا يوجد بريد للمستخدم')
        from apps.settings_app.models import OfficeSettings
        _office_name = OfficeSettings.get_solo().office_name or 'LexOffice Pro'
        tpl = notification.template
        subject = notification.title
        if tpl:
            ctx = notification.extra_data or {}
            subject = Template(str(tpl.email_subject or notification.title)).render(Context(ctx))
            html_body = Template(str(tpl.email_html_template or '{{ body }}')).render(
                Context({**ctx, 'body': notification.body, 'title': notification.title})
            )
        else:
            html_body = notification.body
        plain_body = f'{notification.body}\n\n{_office_name}'
        html_body += f'<br><br><strong>{_office_name}</strong>'
        send_mail(
            subject=subject[:500],
            message=plain_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[to],
            html_message=html_body,
            fail_silently=False,
        )
        notification.status = 'sent'
        notification.sent_at = timezone.now()
        notification.save(update_fields=['status', 'sent_at'])
        NotificationLog.objects.create(notification=notification, action='email_sent', provider_response={})

    def _send_sms(self, notification):
        url = getattr(settings, 'SMS_GATEWAY_URL', '') or ''
        key = getattr(settings, 'SMS_API_KEY', '') or ''
        phone = getattr(notification.recipient, 'phone', '') or ''
        if not url or not phone:
            raise ValueError('إعدادات الرسائل النصية أو الهاتف غير مكتملة')
        from apps.settings_app.models import OfficeSettings
        _office_name = OfficeSettings.get_solo().office_name or 'LexOffice Pro'
        sms_text = f'{notification.title}\n{notification.body}\n\n{_office_name}'
        data = json.dumps({'to': phone, 'message': sms_text, 'key': key}).encode()
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'}, method='POST')
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode('utf-8', errors='replace')
        notification.status = 'sent'
        notification.sent_at = timezone.now()
        notification.save(update_fields=['status', 'sent_at'])
        NotificationLog.objects.create(
            notification=notification,
            action='sms_sent',
            provider_response={'raw': raw[:2000]},
        )

    def _send_whatsapp(self, notification):
        url = getattr(settings, 'WHATSAPP_API_URL', '') or ''
        key = getattr(settings, 'WHATSAPP_API_KEY', '') or ''
        phone = getattr(notification.recipient, 'phone', '') or ''
        if not url or not phone:
            raise ValueError('إعدادات واتساب أو الهاتف غير مكتملة')
        from apps.settings_app.models import OfficeSettings
        _office_name = OfficeSettings.get_solo().office_name or 'LexOffice Pro'
        body_text = f'{notification.title}\n{notification.body}\n\n{_office_name}'
        data = json.dumps(
            {'to': phone, 'text': body_text, 'api_key': key}
        ).encode()
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'}, method='POST')
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode('utf-8', errors='replace')
        notification.status = 'sent'
        notification.sent_at = timezone.now()
        notification.save(update_fields=['status', 'sent_at'])
        NotificationLog.objects.create(
            notification=notification,
            action='whatsapp_sent',
            provider_response={'raw': raw[:2000]},
        )

    def _send_push(self, notification):
        server_key = getattr(settings, 'FCM_SERVER_KEY', '') or ''
        if not server_key:
            raise ValueError('مفتاح FCM غير مُعرّف')
        # FCM HTTP v1 would use OAuth; legacy server key endpoint for compatibility with settings name.
        fcm_url = 'https://fcm.googleapis.com/fcm/send'
        device_token = (notification.extra_data or {}).get('fcm_token') or (notification.extra_data or {}).get(
            'device_token'
        )
        if not device_token:
            raise ValueError('لا يوجد رمز جهاز للإشعار الفوري')
        body = {
            'to': device_token,
            'notification': {'title': notification.title, 'body': notification.body[:1024]},
            'data': {
                'action_url': notification.action_url,
                'entity_type': notification.entity_type,
                'entity_id': notification.entity_id,
            },
        }
        data = json.dumps(body).encode()
        req = urllib.request.Request(
            fcm_url,
            data=data,
            headers={'Content-Type': 'application/json', 'Authorization': f'key={server_key}'},
            method='POST',
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode('utf-8', errors='replace')
        except urllib.error.HTTPError as e:
            raw = e.read().decode('utf-8', errors='replace')
            raise ValueError(raw) from e
        notification.status = 'sent'
        notification.sent_at = timezone.now()
        notification.save(update_fields=['status', 'sent_at'])
        NotificationLog.objects.create(
            notification=notification,
            action='push_sent',
            provider_response={'raw': raw[:2000]},
        )


def process_due_notification(notification):
    """معالجة إشعار واحد مستحق (مهمة مجدولة أو إعادة محاولة)."""
    engine = SmartNotificationEngine()
    if notification.status != 'pending':
        return
    if notification.scheduled_at and notification.scheduled_at > timezone.now():
        return
    engine._dispatch(notification, [notification.channel])
