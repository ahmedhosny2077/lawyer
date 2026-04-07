import logging

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Client

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Client)
def client_post_save_notify(sender, instance, created, **kwargs):
    if kwargs.get('raw'):
        return
    logger.info(
        'عميل %s: %s',
        instance.client_number or instance.pk,
        'تم الإنشاء' if created else 'تم التحديث',
    )
    if not instance.assigned_lawyer_id:
        return
    try:
        from apps.notifications.models import Notification
    except ImportError:
        return
    payload = {
        'user': instance.assigned_lawyer,
        'title': 'عميل جديد' if created else 'تحديث بيانات عميل',
        'message': str(instance.full_name),
    }
    try:
        Notification.objects.create(**payload)
    except TypeError:
        payload.pop('message', None)
        payload['body'] = str(instance.full_name)
        try:
            Notification.objects.create(**payload)
        except Exception:
            logger.debug('تعذّر إنشاء إشعار للعميل (حقول غير متوافقة)', exc_info=True)
    except Exception:
        logger.debug('تعذّر إنشاء إشعار للعميل', exc_info=True)
