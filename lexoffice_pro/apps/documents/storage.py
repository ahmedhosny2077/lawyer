"""تخزين ملفات المستندات (يمكن توسيعه لـ S3 عبر django-storages)."""
from django.conf import settings
from django.core.files.storage import FileSystemStorage


class DocumentFileStorage(FileSystemStorage):
    """تخزين ملفات على نظام الملفات المحلي تحت MEDIA_ROOT."""

    def __init__(self, **kwargs):
        kwargs.setdefault('location', settings.MEDIA_ROOT)
        kwargs.setdefault('base_url', settings.MEDIA_URL)
        super().__init__(**kwargs)
