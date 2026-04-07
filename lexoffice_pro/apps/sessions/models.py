import uuid

from django.conf import settings
from django.db import models


class CourtSession(models.Model):
    SESSION_TYPE_CHOICES = [
        ('hearing', 'جلسة استماع'),
        ('ruling', 'جلسة حكم'),
        ('pleading', 'مرافعة'),
        ('investigation', 'تحقيق'),
        ('mediation', 'وساطة'),
        ('arbitration', 'تحكيم'),
        ('other', 'أخرى'),
    ]

    RESULT_CHOICES = [
        ('postponed', 'تأجيل'),
        ('ruled', 'صدور حكم'),
        ('pleaded', 'تمت المرافعة'),
        ('adjourned', 'رفع الجلسة'),
        ('settled', 'تسوية'),
        ('absent', 'غياب'),
        ('cancelled', 'إلغاء'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.CASCADE,
        related_name='court_sessions',
        verbose_name='القضية',
    )
    session_number = models.PositiveIntegerField(
        verbose_name='رقم الجلسة',
        help_text='رقم تسلسلي للجلسة ضمن القضية (يُحسب تلقائياً)',
        null=True,
        blank=True,
    )
    session_type = models.CharField(
        max_length=20,
        choices=SESSION_TYPE_CHOICES,
        verbose_name='نوع الجلسة (ثابت)',
        blank=True,
    )
    session_type_ref = models.ForeignKey(
        'settings_app.SessionType',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sessions',
        verbose_name='نوع الجلسة',
    )
    scheduled_date = models.DateField(verbose_name='تاريخ الجلسة المقرر')
    scheduled_time = models.TimeField(verbose_name='وقت الجلسة المقرر', null=True, blank=True)
    actual_date = models.DateField(verbose_name='تاريخ الانعقاد الفعلي', null=True, blank=True)
    court_name = models.CharField(max_length=255, verbose_name='اسم المحكمة', blank=True)
    court_room = models.CharField(max_length=100, verbose_name='قاعة المحكمة', blank=True)
    judge_name = models.CharField(max_length=255, verbose_name='اسم القاضي', blank=True)
    result = models.CharField(
        max_length=20,
        choices=RESULT_CHOICES,
        verbose_name='النتيجة',
        blank=True,
    )
    next_session_date = models.DateField(verbose_name='تاريخ الجلسة التالية', null=True, blank=True)
    notes = models.TextField(verbose_name='ملاحظات', blank=True)
    ruling_details = models.TextField(verbose_name='تفاصيل الحكم', blank=True)
    attending_lawyer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='attended_sessions',
        verbose_name='المحامي الحاضر (مستخدم)',
    )
    office_lawyer = models.ForeignKey(
        'settings_app.Lawyer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='attended_sessions',
        verbose_name='المحامي الحاضر',
    )
    reminder_sent = models.BooleanField(default=False, verbose_name='تم إرسال التذكير')
    reminder_sent_levels = models.CharField(
        max_length=100, blank=True, default='',
        verbose_name='مستويات التذكير المرسلة',
        help_text='قائمة مفصولة بفاصلة: 7d,3d,1d,2h',
    )
    reminder_days_before = models.PositiveSmallIntegerField(default=3, verbose_name='أيام التذكير قبل الجلسة')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    class Meta:
        ordering = ['scheduled_date', 'scheduled_time']
        verbose_name = 'جلسة محكمة'
        verbose_name_plural = 'جلسات المحكمة'
        unique_together = [('case', 'session_number')]
        indexes = [
            models.Index(fields=['scheduled_date'], name='idx_session_date'),
            models.Index(fields=['scheduled_date', 'scheduled_time'], name='idx_session_datetime'),
            models.Index(fields=['case', 'scheduled_date'], name='idx_session_case_date'),
        ]

    def __str__(self):
        num = f"جلسة #{self.session_number}" if self.session_number else self.get_session_type_display()
        return f"{num} — {self.scheduled_date} ({self.case_id})"

    def save(self, *args, **kwargs):
        if not self.session_number:
            from django.db import transaction
            with transaction.atomic():
                last = (
                    CourtSession.objects
                    .select_for_update()
                    .filter(case=self.case)
                    .exclude(pk=self.pk)
                    .order_by('-session_number')
                    .values_list('session_number', flat=True)
                    .first()
                )
                self.session_number = (last or 0) + 1
        super().save(*args, **kwargs)
