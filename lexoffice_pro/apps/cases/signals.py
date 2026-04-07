from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .models import Case


def _status_label(choices, value):
    return dict(choices).get(value, value)


def _notify_recipients(case, title, body, action_url):
    try:
        from apps.notifications.models import Notification
    except Exception:
        return

    recipients = []
    if case.lead_lawyer_id:
        recipients.append(case.lead_lawyer)
    recipients.extend(case.team_members.all())
    seen = set()
    for user in recipients:
        if not user or user.pk in seen:
            continue
        seen.add(user.pk)
        Notification.objects.create(
            recipient=user,
            title=title,
            body=body,
            channel='in_app',
            status='pending',
            entity_type='case',
            entity_id=str(case.pk),
            action_url=action_url,
        )


@receiver(pre_save, sender=Case)
def cache_case_status_before_save(sender, instance, **kwargs):
    if not instance.pk:
        instance._previous_case_status = None
        return
    try:
        previous = Case.objects.get(pk=instance.pk)
        instance._previous_case_status = previous.status
    except Case.DoesNotExist:
        instance._previous_case_status = None


@receiver(post_save, sender=Case)
def notify_on_case_status_change(sender, instance, created, **kwargs):
    if created:
        return
    previous = getattr(instance, '_previous_case_status', None)
    if previous is None or previous == instance.status:
        return

    old_label = _status_label(Case.STATUS_CHOICES, previous)
    new_label = instance.get_status_display()
    title = f'تغيير حالة القضية {instance.case_number}'
    body = f'القضية «{instance.title}»: من «{old_label}» إلى «{new_label}».'
    action_url = f'/cases/{instance.pk}/'
    _notify_recipients(instance, title, body, action_url)
