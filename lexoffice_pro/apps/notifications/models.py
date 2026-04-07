import uuid

from django.conf import settings
from django.db import models
from django.template import Context, Template
from django.utils import timezone


class NotificationTemplate(models.Model):
    EVENT_CHOICES = [
        ('case_created', 'إنشاء قضية'),
        ('case_status_changed', 'تغيير حالة القضية'),
        ('case_assigned', 'تعيين قضية'),
        ('case_deadline', 'موعد نهائي للقضية'),
        ('session_reminder_7d', 'تذكير جلسة — قبل 7 أيام'),
        ('session_reminder_3d', 'تذكير جلسة — قبل 3 أيام'),
        ('session_reminder_1d', 'تذكير جلسة — قبل يوم'),
        ('session_reminder_2h', 'تذكير جلسة — قبل ساعتين'),
        ('session_result_entered', 'إدخال نتيجة الجلسة'),
        ('invoice_created', 'إنشاء فاتورة'),
        ('invoice_sent', 'إرسال فاتورة'),
        ('invoice_overdue', 'فاتورة متأخرة'),
        ('invoice_overdue_7d', 'فاتورة متأخرة 7 أيام'),
        ('invoice_overdue_30d', 'فاتورة متأخرة 30 يوماً'),
        ('payment_received', 'استلام دفعة'),
        ('document_uploaded', 'رفع مستند'),
        ('document_expiry_30d', 'انتهاء مستند — 30 يوماً'),
        ('document_expiry_7d', 'انتهاء مستند — 7 أيام'),
        ('client_created', 'إنشاء عميل'),
        ('client_birthday', 'عيد ميلاد عميل'),
        ('task_assigned', 'تعيين مهمة'),
        ('task_due_soon', 'مهمة تقترب موعدها'),
        ('task_overdue', 'مهمة متأخرة'),
        ('system_backup', 'نسخ احتياطي للنظام'),
        ('system_alert', 'تنبيه نظام'),
        ('login_new_device', 'تسجيل دخول من جهاز جديد'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'منخفضة'),
        ('normal', 'عادية'),
        ('high', 'مرتفعة'),
        ('urgent', 'عاجلة'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event_type = models.CharField(
        max_length=64,
        choices=EVENT_CHOICES,
        db_index=True,
        verbose_name='نوع الحدث',
    )
    name = models.CharField(max_length=200, verbose_name='اسم القالب')
    title_ar = models.TextField(verbose_name='عنوان عربي (قالب)')
    title_en = models.TextField(verbose_name='عنوان إنجليزي (قالب)')
    body_ar = models.TextField(verbose_name='نص عربي (قالب)')
    body_en = models.TextField(verbose_name='نص إنجليزي (قالب)')
    email_subject = models.CharField(max_length=500, blank=True, verbose_name='موضوع البريد')
    email_html_template = models.TextField(blank=True, verbose_name='قالب HTML للبريد')
    channels = models.JSONField(default=list, verbose_name='القنوات الافتراضية')
    is_active = models.BooleanField(default=True, verbose_name='نشط')
    is_customizable = models.BooleanField(default=True, verbose_name='قابل للتخصيص')
    priority = models.CharField(
        max_length=16,
        choices=PRIORITY_CHOICES,
        default='normal',
        verbose_name='الأولوية',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    class Meta:
        verbose_name = 'قالب إشعار'
        verbose_name_plural = 'قوالب الإشعارات'
        ordering = ['event_type']

    def __str__(self):
        return self.name

    def render(self, field_name, context=None):
        """تصيير حقل نصي باستخدام محرك قوالب Django."""
        raw = getattr(self, field_name, None)
        if raw is None:
            return ''
        return Template(str(raw)).render(Context(context or {}))


class Notification(models.Model):
    CHANNEL_CHOICES = [
        ('in_app', 'داخل التطبيق'),
        ('email', 'بريد إلكتروني'),
        ('sms', 'رسالة نصية'),
        ('whatsapp', 'واتساب'),
        ('push', 'إشعار فوري'),
    ]

    STATUS_CHOICES = [
        ('pending', 'قيد الانتظار'),
        ('sent', 'مُرسل'),
        ('delivered', 'تم التسليم'),
        ('read', 'مقروء'),
        ('failed', 'فشل'),
        ('dismissed', 'مُهمَل'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
        verbose_name='القالب',
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='المستلم',
    )
    title = models.CharField(max_length=500, verbose_name='العنوان')
    body = models.TextField(verbose_name='النص')
    channel = models.CharField(
        max_length=20,
        choices=CHANNEL_CHOICES,
        verbose_name='القناة',
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='الحالة',
    )
    entity_type = models.CharField(max_length=64, blank=True, verbose_name='نوع الكيان')
    entity_id = models.CharField(max_length=64, blank=True, verbose_name='معرّف الكيان')
    action_url = models.CharField(max_length=2048, blank=True, verbose_name='رابط الإجراء')
    icon = models.CharField(max_length=120, blank=True, verbose_name='أيقونة')
    color = models.CharField(max_length=32, blank=True, verbose_name='لون')
    scheduled_at = models.DateTimeField(null=True, blank=True, verbose_name='موعد الإرسال')
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name='وقت الإرسال')
    read_at = models.DateTimeField(null=True, blank=True, verbose_name='وقت القراءة')
    extra_data = models.JSONField(default=dict, blank=True, verbose_name='بيانات إضافية')
    error_message = models.TextField(blank=True, verbose_name='رسالة الخطأ')
    retry_count = models.PositiveSmallIntegerField(default=0, verbose_name='عدد إعادة المحاولة')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')

    class Meta:
        verbose_name = 'إشعار'
        verbose_name_plural = 'الإشعارات'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'status'], name='notif_recipient_status_idx'),
            models.Index(fields=['recipient', 'read_at'], name='notif_recipient_read_idx'),
            models.Index(fields=['scheduled_at', 'status'], name='notif_scheduled_status_idx'),
        ]

    def __str__(self):
        return f'{self.title[:50]} — {self.recipient}'

    def mark_as_read(self):
        if self.status != 'read':
            self.status = 'read'
            self.read_at = timezone.now()
            self.save(update_fields=['status', 'read_at'])


class UserNotificationPreference(models.Model):
    LANGUAGE_CHOICES = [
        ('ar', 'العربية'),
        ('en', 'English'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notification_preferences',
        verbose_name='المستخدم',
    )
    in_app_enabled = models.BooleanField(default=True, verbose_name='إشعارات داخل التطبيق')
    email_enabled = models.BooleanField(default=True, verbose_name='البريد الإلكتروني')
    sms_enabled = models.BooleanField(default=False, verbose_name='الرسائل النصية')
    whatsapp_enabled = models.BooleanField(default=False, verbose_name='واتساب')
    push_enabled = models.BooleanField(default=True, verbose_name='الإشعارات الفورية')
    quiet_hours_enabled = models.BooleanField(default=False, verbose_name='تفعيل ساعات الهدوء')
    quiet_start = models.TimeField(null=True, blank=True, verbose_name='بداية الهدوء')
    quiet_end = models.TimeField(null=True, blank=True, verbose_name='نهاية الهدوء')
    event_preferences = models.JSONField(default=dict, blank=True, verbose_name='تفضيلات الأحداث')
    digest_enabled = models.BooleanField(default=False, verbose_name='ملخص يومي')
    digest_time = models.TimeField(null=True, blank=True, verbose_name='وقت الملخص')
    language = models.CharField(
        max_length=8,
        choices=LANGUAGE_CHOICES,
        default='ar',
        verbose_name='اللغة',
    )
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    class Meta:
        verbose_name = 'تفضيلات الإشعارات'
        verbose_name_plural = 'تفضيلات الإشعارات'

    def __str__(self):
        return f'تفضيلات — {self.user}'


class NotificationLog(models.Model):
    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name='logs',
        verbose_name='الإشعار',
    )
    action = models.CharField(max_length=64, verbose_name='الإجراء')
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name='الوقت')
    provider_response = models.JSONField(default=dict, blank=True, verbose_name='استجابة المزوّد')
    error = models.TextField(blank=True, verbose_name='خطأ')

    class Meta:
        verbose_name = 'سجل إشعار'
        verbose_name_plural = 'سجلات الإشعارات'
        ordering = ['-timestamp']

    def __str__(self):
        return f'{self.action} @ {self.timestamp}'
