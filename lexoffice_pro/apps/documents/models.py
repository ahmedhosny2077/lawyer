import uuid

from django.conf import settings
from django.db import models
from django.utils.text import get_valid_filename

from .utils import guess_file_type


def document_upload_to(instance, filename):
    safe = get_valid_filename(filename)
    if instance.case_id:
        case = instance.case
        case_key = getattr(case, 'case_number', None) or str(case.pk)
        return f'documents/cases/{case_key}/{safe}'
    return f'documents/general/{safe}'


class Document(models.Model):
    DOCUMENT_TYPE_CHOICES = [
        ('contract', 'عقد'),
        ('power_of_attorney', 'توكيل'),
        ('court_order', 'أمر محكمة'),
        ('ruling', 'حكم'),
        ('correspondence', 'مراسلات'),
        ('evidence', 'دليل'),
        ('pleading', 'لائحة / مذكرة'),
        ('invoice', 'فاتورة'),
        ('other', 'أخرى'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=300, verbose_name='العنوان')
    document_type = models.CharField(
        max_length=32,
        choices=DOCUMENT_TYPE_CHOICES,
        verbose_name='نوع المستند',
    )
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documents',
        verbose_name='القضية',
    )
    client = models.ForeignKey(
        'clients.Client',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documents',
        verbose_name='العميل',
    )
    file = models.FileField(
        upload_to=document_upload_to,
        verbose_name='الملف',
    )
    file_size = models.PositiveBigIntegerField(default=0, editable=False, verbose_name='حجم الملف (بايت)')
    file_type = models.CharField(max_length=120, blank=True, editable=False, verbose_name='نوع الملف (MIME)')
    description = models.TextField(blank=True, verbose_name='الوصف')
    document_date = models.DateField(null=True, blank=True, verbose_name='تاريخ المستند')
    expiry_date = models.DateField(null=True, blank=True, verbose_name='تاريخ الانتهاء')
    is_confidential = models.BooleanField(default=False, verbose_name='سري')
    is_signed = models.BooleanField(default=False, verbose_name='موقّع')
    tags = models.JSONField(default=list, blank=True, verbose_name='وسوم')
    version = models.PositiveIntegerField(default=1, verbose_name='الإصدار')
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='uploaded_documents',
        verbose_name='رفع بواسطة',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')

    class Meta:
        verbose_name = 'مستند'
        verbose_name_plural = 'المستندات'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['expiry_date'], name='doc_expiry_date_idx'),
            models.Index(fields=['document_type'], name='doc_type_idx'),
            models.Index(fields=['created_at'], name='doc_created_at_idx'),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if self.file:
            try:
                self.file_size = self.file.size
            except (OSError, ValueError, FileNotFoundError):
                self.file_size = 0
            name = getattr(self.file, 'name', '') or ''
            content_type = getattr(self.file, 'content_type', None)
            self.file_type = guess_file_type(name, content_type)
        super().save(*args, **kwargs)
