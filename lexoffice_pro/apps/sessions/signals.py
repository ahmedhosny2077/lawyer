from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.utils import timezone

from .models import CourtSession


def _refresh_case_next_session_date(case_id):
    from django.apps import apps

    Case = apps.get_model('cases', 'Case')
    today = timezone.now().date()
    qs = CourtSession.objects.filter(case_id=case_id)
    upcoming = (
        qs.filter(scheduled_date__gte=today)
        .order_by('scheduled_date', 'scheduled_time')
        .first()
    )
    if upcoming:
        next_date = upcoming.scheduled_date
    else:
        next_date = (
            qs.exclude(next_session_date__isnull=True)
            .order_by('next_session_date')
            .values_list('next_session_date', flat=True)
            .first()
        )
    Case.objects.filter(pk=case_id).update(next_session_date=next_date)


@receiver(post_save, sender=CourtSession)
def court_session_saved_update_case(sender, instance, **kwargs):
    _refresh_case_next_session_date(instance.case_id)


@receiver(post_delete, sender=CourtSession)
def court_session_deleted_update_case(sender, instance, **kwargs):
    _refresh_case_next_session_date(instance.case_id)
