import uuid

from django.conf import settings
from django.db import models
from django.urls import reverse


class Case(models.Model):
    CASE_TYPE_CHOICES = [
        ('civil', 'مدني'),
        ('criminal', 'جنائي'),
        ('commercial', 'تجاري'),
        ('family', 'أسرة وأحوال شخصية'),
        ('labor', 'عمالي'),
        ('administrative', 'إداري'),
        ('real_estate', 'عقاري'),
        ('intellectual_property', 'ملكية فكرية'),
        ('arbitration', 'تحكيم'),
        ('consultation', 'استشارة قانونية'),
        ('other', 'أخرى'),
    ]

    STATUS_CHOICES = [
        ('new', 'جديدة'),
        ('active', 'نشطة'),
        ('on_hold', 'موقوفة'),
        ('closed_won', 'مغلقة - كسبنا'),
        ('closed_lost', 'مغلقة - خسرنا'),
        ('closed_settled', 'مغلقة - تسوية'),
        ('appeal', 'استئناف'),
        ('cassation', 'تمييز/نقض'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'منخفضة'),
        ('medium', 'متوسطة'),
        ('high', 'عالية'),
        ('urgent', 'عاجلة'),
    ]

    COURT_TYPE_CHOICES = [
        ('primary', 'ابتدائية'),
        ('appeal', 'استئناف'),
        ('cassation', 'تمييز'),
        ('administrative', 'إدارية'),
        ('commercial', 'تجارية'),
        ('labor', 'عمالية'),
        ('personal_status', 'أحوال شخصية'),
        ('constitutional', 'دستورية'),
    ]

    FEE_TYPE_CHOICES = [
        ('fixed', 'مبلغ ثابت'),
        ('percentage', 'نسبة مئوية'),
        ('hourly', 'بالساعة'),
        ('mixed', 'مختلط'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case_number = models.CharField(
        max_length=30,
        unique=True,
        blank=True,
        verbose_name='رقم القضية الداخلي',
    )
    court_auto_number = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='الرقم الآلي',
        help_text='الرقم الآلي الصادر من المحكمة',
    )
    court_case_number = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='رقم الدعوى بالمحكمة',
    )
    case_year = models.IntegerField(null=True, blank=True, verbose_name='سنة القضية')

    title = models.CharField(max_length=300, verbose_name='عنوان القضية')
    case_type = models.CharField(
        max_length=30,
        choices=CASE_TYPE_CHOICES,
        verbose_name='نوع القضية',
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='new',
        verbose_name='الحالة',
    )
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='medium',
        verbose_name='الأولوية',
    )

    client = models.ForeignKey(
        'clients.Client',
        on_delete=models.PROTECT,
        related_name='cases',
        verbose_name='العميل',
    )
    opponent_name = models.CharField(max_length=200, blank=True, verbose_name='الخصم')
    opponent_lawyer = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='محامي الخصم',
    )

    court_type = models.CharField(
        max_length=20,
        choices=COURT_TYPE_CHOICES,
        blank=True,
        verbose_name='نوع المحكمة',
    )
    court_name = models.CharField(max_length=200, blank=True, verbose_name='اسم المحكمة')
    court_circuit = models.CharField(max_length=100, blank=True, verbose_name='الدائرة')
    judge_name = models.CharField(max_length=200, blank=True, verbose_name='القاضي')

    case_value = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        null=True,
        blank=True,
        verbose_name='قيمة الدعوى',
    )
    agreed_fee = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        null=True,
        blank=True,
        verbose_name='الأتعاب المتفق عليها',
    )
    fee_type = models.CharField(
        max_length=20,
        choices=FEE_TYPE_CHOICES,
        default='fixed',
        verbose_name='نوع الأتعاب',
    )
    hourly_rate = models.DecimalField(
        max_digits=8,
        decimal_places=3,
        null=True,
        blank=True,
        verbose_name='سعر الساعة',
    )

    filing_date = models.DateField(null=True, blank=True, verbose_name='تاريخ رفع القضية')
    opening_date = models.DateField(auto_now_add=True, verbose_name='تاريخ فتح الملف')
    closing_date = models.DateField(null=True, blank=True, verbose_name='تاريخ الإغلاق')
    next_session_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='موعد الجلسة القادمة',
    )

    lead_lawyer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lead_cases',
        verbose_name='المحامي المسؤول (مستخدم)',
    )
    office_lawyer = models.ForeignKey(
        'settings_app.Lawyer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cases',
        verbose_name='المحامي المسؤول',
    )
    case_category = models.ForeignKey(
        'settings_app.CaseCategory',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cases',
        verbose_name='تصنيف القضية',
    )
    court_ref = models.ForeignKey(
        'settings_app.CourtList',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cases',
        verbose_name='المحكمة',
    )
    team_members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='team_cases',
        verbose_name='فريق العمل',
    )

    description = models.TextField(blank=True, verbose_name='وصف القضية')
    internal_notes = models.TextField(blank=True, verbose_name='ملاحظات داخلية')
    outcome = models.TextField(blank=True, verbose_name='نتيجة القضية')
    tags = models.JSONField(default=list, blank=True, verbose_name='التصنيفات')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_cases',
        verbose_name='أنشئ بواسطة',
    )

    class Meta:
        verbose_name = 'قضية'
        verbose_name_plural = 'القضايا'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status'], name='idx_case_status'),
            models.Index(fields=['case_type'], name='idx_case_type'),
            models.Index(fields=['priority'], name='idx_case_priority'),
            models.Index(fields=['status', 'created_at'], name='idx_case_status_created'),
            models.Index(fields=['client', 'status'], name='idx_case_client_status'),
        ]

    def __str__(self):
        return f'{self.case_number} - {self.title}'

    def get_absolute_url(self):
        return reverse('cases:detail', kwargs={'pk': self.pk})

    def save(self, *args, **kwargs):
        if not self.case_number:
            from .utils import generate_case_number

            self.case_number = generate_case_number()
        super().save(*args, **kwargs)


class CaseUpdate(models.Model):
    case = models.ForeignKey(
        Case,
        on_delete=models.CASCADE,
        related_name='updates',
        verbose_name='القضية',
    )
    update_text = models.TextField(verbose_name='نص التحديث')
    update_date = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ التحديث')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='case_updates',
        verbose_name='أنشئ بواسطة',
    )
    is_important = models.BooleanField(default=False, verbose_name='مهم')

    class Meta:
        verbose_name = 'تحديث قضية'
        verbose_name_plural = 'تحديثات القضايا'
        ordering = ['-update_date']

    def __str__(self):
        return f'{self.case.case_number} — {self.update_date:%Y-%m-%d}'
