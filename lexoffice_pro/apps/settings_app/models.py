import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _


def office_logo_upload(instance, filename):
    return f'office/logo/{filename}'


def invoice_template_logo_upload(instance, filename):
    return f'invoice_templates/{instance.pk or "new"}/{filename}'


CURRENCY_CHOICES = [
    ('SAR', 'ريال سعودي (SAR)'),
    ('AED', 'درهم إماراتي (AED)'),
    ('KWD', 'دينار كويتي (KWD)'),
    ('BHD', 'دينار بحريني (BHD)'),
    ('QAR', 'ريال قطري (QAR)'),
    ('OMR', 'ريال عماني (OMR)'),
    ('EGP', 'جنيه مصري (EGP)'),
    ('JOD', 'دينار أردني (JOD)'),
    ('IQD', 'دينار عراقي (IQD)'),
    ('USD', 'دولار أمريكي (USD)'),
    ('EUR', 'يورو (EUR)'),
    ('GBP', 'جنيه إسترليني (GBP)'),
    ('TRY', 'ليرة تركية (TRY)'),
    ('OTHER', 'أخرى'),
]

CURRENCY_SYMBOLS = {
    'SAR': 'ر.س', 'AED': 'د.إ', 'KWD': 'د.ك', 'BHD': 'د.ب',
    'QAR': 'ر.ق', 'OMR': 'ر.ع', 'EGP': 'ج.م', 'JOD': 'د.أ',
    'IQD': 'د.ع', 'USD': '$', 'EUR': '€', 'GBP': '£', 'TRY': '₺',
    'OTHER': '',
}

WHATSAPP_PROVIDER_CHOICES = [
    ('t7km', 'T7km'),
    ('fonnte', 'Fonnte'),
    ('ultramsg', 'Ultramsg'),
    ('custom', 'مخصص (Custom)'),
]

COUNTRY_CODE_CHOICES = [
    ('+966', '🇸🇦 السعودية (+966)'),
    ('+971', '🇦🇪 الإمارات (+971)'),
    ('+965', '🇰🇼 الكويت (+965)'),
    ('+973', '🇧🇭 البحرين (+973)'),
    ('+974', '🇶🇦 قطر (+974)'),
    ('+968', '🇴🇲 عمان (+968)'),
    ('+20', '🇪🇬 مصر (+20)'),
    ('+962', '🇯🇴 الأردن (+962)'),
    ('+964', '🇮🇶 العراق (+964)'),
    ('+961', '🇱🇧 لبنان (+961)'),
    ('+212', '🇲🇦 المغرب (+212)'),
    ('+216', '🇹🇳 تونس (+216)'),
    ('+213', '🇩🇿 الجزائر (+213)'),
    ('+90', '🇹🇷 تركيا (+90)'),
    ('+1', '🇺🇸 أمريكا (+1)'),
    ('+44', '🇬🇧 بريطانيا (+44)'),
]

REMINDER_TIMING_CHOICES = [
    ('30min', 'قبل 30 دقيقة'),
    ('1h', 'قبل ساعة'),
    ('2h', 'قبل ساعتين'),
    ('1d', 'قبل يوم'),
]


class OfficeSettings(models.Model):
    """إعدادات المكتب (سجل واحد — مفتاح ثابت 1)."""

    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)

    # ─── App Settings ───
    office_name = models.CharField(max_length=200, verbose_name=_('اسم المكتب'))
    office_name_en = models.CharField(max_length=200, blank=True, verbose_name=_('اسم المكتب (إنجليزي)'))
    office_logo = models.ImageField(
        upload_to=office_logo_upload, blank=True, null=True, verbose_name=_('شعار المكتب'),
    )
    phone = models.CharField(max_length=40, blank=True, verbose_name=_('الهاتف'))
    email = models.EmailField(blank=True, verbose_name=_('البريد الإلكتروني'))
    address = models.TextField(blank=True, verbose_name=_('العنوان'))
    address_en = models.TextField(blank=True, verbose_name=_('العنوان (إنجليزي)'))
    tax_number = models.CharField(max_length=50, blank=True, verbose_name=_('الرقم الضريبي'))
    tax_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=0, blank=True, verbose_name=_('نسبة الضريبة %'),
    )
    currency = models.CharField(
        max_length=10, default='SAR', choices=CURRENCY_CHOICES, verbose_name=_('العملة'),
    )
    currency_symbol = models.CharField(max_length=10, default='ر.س', verbose_name=_('رمز العملة'))
    show_currency_in_invoice = models.BooleanField(default=True, verbose_name=_('إظهار رمز العملة في الفاتورة'))

    office_lawyer_names = models.TextField(
        blank=True, default='',
        verbose_name=_('أسماء محامي المكتب (الترويسة)'),
        help_text=_('أسماء المحامين التي تظهر في ترويسة كشوف الحسابات والفواتير — JSON'),
    )
    default_language = models.CharField(
        max_length=5, choices=[('ar', 'العربية'), ('en', 'English')],
        default='ar', verbose_name=_('اللغة الافتراضية'),
    )
    booking_buffer_minutes = models.PositiveIntegerField(
        default=15, verbose_name=_('الفاصل بين الحجوزات (دقائق)'),
    )
    ui_zoom = models.PositiveIntegerField(
        default=100, validators=[MinValueValidator(70), MaxValueValidator(120)],
        verbose_name=_('تكبير الواجهة %'),
    )

    # ─── Notifications & Alerts ───
    enable_email_notifications = models.BooleanField(default=False, verbose_name=_('تفعيل إشعارات البريد'))
    enable_session_reminders = models.BooleanField(default=True, verbose_name=_('تذكير بالجلسات القادمة'))
    session_reminder_days = models.PositiveIntegerField(default=3, verbose_name=_('التذكير قبل الجلسة (أيام)'))
    enable_invoice_due_alerts = models.BooleanField(default=True, verbose_name=_('تنبيه استحقاق الفواتير'))
    invoice_due_alert_days = models.PositiveIntegerField(default=7, verbose_name=_('التنبيه قبل الاستحقاق (أيام)'))
    enable_case_deadline_alerts = models.BooleanField(default=True, verbose_name=_('تنبيه مواعيد القضايا'))

    # ─── Display & Theme ───
    sidebar_style = models.CharField(
        max_length=20, choices=[('expanded', 'موسّع'), ('compact', 'مضغوط'), ('icons_only', 'أيقونات فقط')],
        default='expanded', verbose_name=_('نمط الشريط الجانبي'),
    )

    # ─── Sidebar Customization ───
    SIDEBAR_COLOR_CHOICES = [
        ('transparent', 'شفاف'),
        ('#1e293b', 'كحلي داكن (افتراضي)'),
        ('#0f172a', 'أسود داكن'),
        ('#1a1a2e', 'كحلي غامق'),
        ('#16213e', 'أزرق داكن'),
        ('#0d1b2a', 'نيلي'),
        ('#1b2838', 'رمادي داكن'),
        ('#2d1b69', 'بنفسجي داكن'),
        ('#1b4332', 'أخضر داكن'),
        ('#3c1518', 'أحمر داكن'),
        ('#1c1917', 'بني داكن'),
    ]
    SIDEBAR_FONT_SIZE_CHOICES = [
        ('xs', 'صغير جداً'),
        ('sm', 'صغير (افتراضي)'),
        ('base', 'متوسط'),
        ('lg', 'كبير'),
    ]
    SIDEBAR_ICON_SIZE_CHOICES = [
        ('4', 'صغير'),
        ('5', 'متوسط (افتراضي)'),
        ('6', 'كبير'),
    ]
    sidebar_bg_color = models.CharField(
        max_length=20, choices=SIDEBAR_COLOR_CHOICES,
        default='#1e293b', verbose_name=_('لون خلفية الشريط الجانبي'),
    )
    sidebar_bg_color_dark = models.CharField(
        max_length=20, choices=SIDEBAR_COLOR_CHOICES,
        default='#0f172a', verbose_name=_('لون خلفية الشريط (الوضع الداكن)'),
    )
    sidebar_font_size = models.CharField(
        max_length=10, choices=SIDEBAR_FONT_SIZE_CHOICES,
        default='sm', verbose_name=_('حجم خط الشريط الجانبي'),
    )
    sidebar_icon_size = models.CharField(
        max_length=5, choices=SIDEBAR_ICON_SIZE_CHOICES,
        default='5', verbose_name=_('حجم أيقونات الشريط الجانبي'),
    )
    sidebar_show_logo_text = models.BooleanField(
        default=True, verbose_name=_('إظهار نص الشعار'),
    )
    sidebar_show_user_email = models.BooleanField(
        default=True, verbose_name=_('إظهار بريد المستخدم'),
    )
    sidebar_show_user_role = models.BooleanField(
        default=True, verbose_name=_('إظهار دور المستخدم'),
    )
    sidebar_active_color = models.CharField(
        max_length=20, default='#2563eb', verbose_name=_('لون العنصر النشط'),
    )
    sidebar_hover_opacity = models.PositiveIntegerField(
        default=8, validators=[MinValueValidator(3), MaxValueValidator(20)],
        verbose_name=_('شفافية تأثير التمرير %'),
    )
    sidebar_border_radius = models.CharField(
        max_length=10, choices=[
            ('lg', 'مستدير قليل'),
            ('xl', 'مستدير (افتراضي)'),
            ('2xl', 'مستدير جداً'),
            ('full', 'مستدير بالكامل'),
        ],
        default='xl', verbose_name=_('استدارة زوايا العناصر'),
    )
    SIDEBAR_TEXT_COLOR_CHOICES = [
        ('#ffffff', 'أبيض (افتراضي)'),
        ('#f8fafc', 'أبيض فاتح'),
        ('#e2e8f0', 'رمادي فاتح'),
        ('#cbd5e1', 'رمادي'),
        ('#94a3b8', 'رمادي متوسط'),
        ('#1e293b', 'كحلي داكن'),
        ('#0f172a', 'أسود داكن'),
        ('#334155', 'رمادي داكن'),
        ('#111827', 'أسود'),
        ('#000000', 'أسود خالص'),
    ]
    sidebar_text_color = models.CharField(
        max_length=20, choices=SIDEBAR_TEXT_COLOR_CHOICES,
        default='#ffffff', verbose_name=_('لون خط الشريط الجانبي'),
    )
    sidebar_text_color_dark = models.CharField(
        max_length=20, choices=SIDEBAR_TEXT_COLOR_CHOICES,
        default='#ffffff', verbose_name=_('لون خط الشريط (الوضع الداكن)'),
    )
    sidebar_collapsed_default = models.BooleanField(
        default=False, verbose_name=_('طي الشريط تلقائياً عند الدخول'),
    )

    date_format = models.CharField(
        max_length=20, choices=[
            ('YYYY-MM-DD', '2026-04-04'),
            ('DD/MM/YYYY', '04/04/2026'),
            ('DD-MM-YYYY', '04-04-2026'),
            ('MM/DD/YYYY', '04/04/2026'),
        ],
        default='YYYY-MM-DD', verbose_name=_('تنسيق التاريخ'),
    )
    time_format = models.CharField(
        max_length=10, choices=[('24h', '24 ساعة'), ('12h', '12 ساعة AM/PM')],
        default='24h', verbose_name=_('تنسيق الوقت'),
    )
    records_per_page = models.PositiveIntegerField(
        default=20, verbose_name=_('عدد السجلات في الصفحة'),
    )

    # ─── Security ───
    session_timeout_minutes = models.PositiveIntegerField(
        default=60, verbose_name=_('انتهاء الجلسة (دقائق)'),
    )
    enable_two_factor = models.BooleanField(default=False, verbose_name=_('تفعيل التحقق بخطوتين'))
    max_login_attempts = models.PositiveIntegerField(
        default=5, verbose_name=_('أقصى محاولات تسجيل دخول فاشلة'),
    )
    password_min_length = models.PositiveIntegerField(
        default=8, verbose_name=_('الحد الأدنى لطول كلمة المرور'),
    )

    # ─── Documents & Files ───
    max_file_upload_mb = models.PositiveIntegerField(
        default=10, verbose_name=_('أقصى حجم رفع ملف (ميجابايت)'),
    )
    allowed_file_types = models.CharField(
        max_length=300, default='pdf,doc,docx,jpg,png,xls,xlsx',
        verbose_name=_('أنواع الملفات المسموحة'),
    )
    auto_generate_invoice_number = models.BooleanField(
        default=True, verbose_name=_('ترقيم تلقائي للفواتير'),
    )
    invoice_number_prefix = models.CharField(
        max_length=20, default='INV-', blank=True,
        verbose_name=_('بادئة رقم الفاتورة'),
    )
    auto_generate_case_number = models.BooleanField(
        default=True, verbose_name=_('ترقيم تلقائي للقضايا'),
    )
    case_number_prefix = models.CharField(
        max_length=20, default='CASE-', blank=True,
        verbose_name=_('بادئة رقم القضية'),
    )

    # ─── Invoice Settings ───
    invoice_header = models.TextField(blank=True, verbose_name=_('رأس الفاتورة'))
    invoice_footer = models.TextField(blank=True, verbose_name=_('تذييل الفاتورة'))
    show_logo_in_invoice = models.BooleanField(default=True, verbose_name=_('إظهار الشعار في الفاتورة'))
    show_tax_in_invoice = models.BooleanField(default=True, verbose_name=_('إظهار الضريبة في الفاتورة'))

    # ─── Working Hours ───
    work_start_time = models.TimeField(null=True, blank=True, verbose_name=_('وقت بدء العمل'))
    work_end_time = models.TimeField(null=True, blank=True, verbose_name=_('وقت إنهاء العمل'))

    # ─── Backup Settings ───
    auto_backup_enabled = models.BooleanField(default=False, verbose_name=_('تفعيل النسخ الاحتياطي التلقائي'))
    backup_interval_hours = models.PositiveIntegerField(
        default=24, verbose_name=_('فترة النسخ الاحتياطي (ساعات)'),
    )
    backup_retention_days = models.PositiveIntegerField(
        default=30, verbose_name=_('مدة الاحتفاظ بالنسخ (أيام)'),
    )
    backup_compression = models.BooleanField(default=True, verbose_name=_('ضغط النسخ الاحتياطية'))
    backup_max_count = models.PositiveIntegerField(
        default=50, verbose_name=_('الحد الأقصى لعدد النسخ'),
    )
    last_backup_at = models.DateTimeField(null=True, blank=True, verbose_name=_('آخر نسخ احتياطي'))
    backup_include_media = models.BooleanField(default=True, verbose_name=_('تضمين الملفات المرفقة'))

    # ─── WhatsApp Settings ───
    whatsapp_enabled = models.BooleanField(default=False, verbose_name=_('تفعيل واتساب'))
    whatsapp_provider = models.CharField(
        max_length=20, choices=WHATSAPP_PROVIDER_CHOICES,
        default='t7km', blank=True, verbose_name=_('مزود واتساب'),
    )
    whatsapp_api_token = models.CharField(max_length=500, blank=True, verbose_name=_('رمز API'))
    whatsapp_instance_id = models.CharField(max_length=100, blank=True, verbose_name=_('معرّف الحساب'))
    whatsapp_custom_api_url = models.URLField(max_length=500, blank=True, verbose_name=_('رابط API مخصص'))
    whatsapp_country_code = models.CharField(
        max_length=10, choices=COUNTRY_CODE_CHOICES,
        default='+966', verbose_name=_('رمز الدولة الافتراضي'),
    )
    whatsapp_send_invoice_pdf = models.BooleanField(default=False, verbose_name=_('إرسال فاتورة PDF'))
    whatsapp_auto_reminder = models.BooleanField(default=False, verbose_name=_('تذكير تلقائي بالمواعيد'))
    whatsapp_reminder_timing = models.CharField(
        max_length=10, choices=REMINDER_TIMING_CHOICES,
        default='1h', verbose_name=_('توقيت التذكير'),
    )
    whatsapp_reminder_template = models.TextField(
        blank=True,
        default='مرحباً {customer_name}، نذكرك بموعدك في {spa_name} بتاريخ {date} الساعة {time} للخدمة: {service_name}',
        verbose_name=_('قالب رسالة التذكير'),
    )

    # ─── License ───
    license_key = models.CharField(max_length=200, blank=True, verbose_name=_('مفتاح الترخيص'))
    license_status = models.CharField(
        max_length=20, choices=[
            ('active', 'نشط'), ('trial', 'تجريبي'), ('expired', 'منتهي'), ('invalid', 'غير صالح'),
        ], default='trial', verbose_name=_('حالة الترخيص'),
    )
    license_expiry_date = models.DateField(null=True, blank=True, verbose_name=_('تاريخ انتهاء الترخيص'))

    # ─── About ───
    app_version = models.CharField(max_length=20, default='1.0.0', verbose_name=_('إصدار البرنامج'))
    developer_name = models.CharField(max_length=200, default='LexOffice Pro Team', verbose_name=_('اسم المطور'))
    developer_website = models.URLField(max_length=300, blank=True, verbose_name=_('موقع المطور'))

    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('آخر تحديث'))

    class Meta:
        verbose_name = _('إعدادات المكتب')
        verbose_name_plural = _('إعدادات المكتب')

    def __str__(self):
        return self.office_name

    def save(self, *args, **kwargs):
        self.pk = 1
        if self.currency and self.currency in CURRENCY_SYMBOLS:
            self.currency_symbol = CURRENCY_SYMBOLS[self.currency]
        super().save(*args, **kwargs)
        from django.core.cache import cache
        cache.delete('office_settings_solo')

    def delete(self, *args, **kwargs):
        raise ValidationError(_('لا يمكن حذف إعدادات المكتب.'))

    @classmethod
    def get_solo(cls):
        from django.core.cache import cache
        cache_key = 'office_settings_solo'
        obj = cache.get(cache_key)
        if obj is None:
            obj, _ = cls.objects.get_or_create(
                pk=1, defaults={'office_name': 'LexOffice Pro'},
            )
            cache.set(cache_key, obj, 300)
        return obj


class InvoiceTemplate(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150, verbose_name=_('اسم القالب'))
    header_text = models.TextField(blank=True, verbose_name=_('نص الترويسة'))
    footer_text = models.TextField(blank=True, verbose_name=_('نص التذييل'))
    logo = models.ImageField(
        upload_to=invoice_template_logo_upload, blank=True, null=True, verbose_name=_('الشعار'),
    )
    is_default = models.BooleanField(default=False, verbose_name=_('افتراضي'))

    class Meta:
        verbose_name = _('قالب فاتورة')
        verbose_name_plural = _('قوالب الفواتير')
        ordering = ['-is_default', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.is_default:
            InvoiceTemplate.objects.filter(is_default=True).update(is_default=False)
        super().save(*args, **kwargs)


class CourtList(models.Model):
    COURT_TYPE_CHOICES = [
        ('primary', _('ابتدائية')),
        ('appeal', _('استئناف')),
        ('cassation', _('تمييز')),
        ('administrative', _('إدارية')),
        ('commercial', _('تجارية')),
        ('labor', _('عمالية')),
        ('personal_status', _('أحوال شخصية')),
        ('constitutional', _('دستورية')),
        ('other', _('أخرى')),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, verbose_name=_('اسم المحكمة'))
    court_type = models.CharField(
        max_length=30, choices=COURT_TYPE_CHOICES, default='primary',
        verbose_name=_('نوع المحكمة'),
    )
    address = models.TextField(blank=True, verbose_name=_('العنوان'))
    phone = models.CharField(max_length=40, blank=True, verbose_name=_('الهاتف'))
    is_active = models.BooleanField(default=True, verbose_name=_('نشط'))

    class Meta:
        verbose_name = _('محكمة (قائمة)')
        verbose_name_plural = _('قائمة المحاكم')
        ordering = ['name']

    def __str__(self):
        return self.name


class Lawyer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, verbose_name=_('اسم المحامي'))
    phone = models.CharField(max_length=30, blank=True, verbose_name=_('الهاتف'))
    email = models.EmailField(blank=True, verbose_name=_('البريد الإلكتروني'))
    specialization = models.CharField(max_length=200, blank=True, verbose_name=_('التخصص'))
    is_active = models.BooleanField(default=True, verbose_name=_('نشط'))
    is_office_lawyer = models.BooleanField(
        default=False,
        verbose_name=_('محامي مكتب رئيسي'),
        help_text=_('يظهر اسمه في ترويسة كشوف الحسابات والفواتير'),
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('تاريخ الإضافة'))

    class Meta:
        verbose_name = _('محامي')
        verbose_name_plural = _('المحامون')
        ordering = ['name']

    def __str__(self):
        return self.name


class CaseCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, verbose_name=_('اسم نوع القضية'))
    slug = models.SlugField(max_length=50, unique=True, allow_unicode=True, verbose_name=_('المعرّف'))
    color = models.CharField(max_length=7, default='#6366f1', verbose_name=_('اللون'))
    is_active = models.BooleanField(default=True, verbose_name=_('نشط'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('تاريخ الإضافة'))

    class Meta:
        verbose_name = _('نوع قضية')
        verbose_name_plural = _('أنواع القضايا')
        ordering = ['name']

    def __str__(self):
        return self.name


class SessionType(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, verbose_name=_('اسم نوع الجلسة'))
    color = models.CharField(max_length=7, default='#ef4444', verbose_name=_('اللون'))
    is_active = models.BooleanField(default=True, verbose_name=_('نشط'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('تاريخ الإضافة'))

    class Meta:
        verbose_name = _('نوع جلسة')
        verbose_name_plural = _('أنواع الجلسات')
        ordering = ['name']

    def __str__(self):
        return self.name


class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ('create', _('إنشاء')),
        ('update', _('تعديل')),
        ('delete', _('حذف')),
        ('login', _('تسجيل دخول')),
        ('logout', _('تسجيل خروج')),
        ('backup', _('نسخ احتياطي')),
        ('restore', _('استعادة')),
        ('reset', _('إعادة ضبط')),
        ('export', _('تصدير')),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name='activity_logs', verbose_name=_('المستخدم'),
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES, verbose_name=_('الإجراء'))
    model_name = models.CharField(max_length=100, blank=True, verbose_name=_('اسم النموذج'))
    object_repr = models.CharField(max_length=300, blank=True, verbose_name=_('وصف الكائن'))
    details = models.TextField(blank=True, verbose_name=_('التفاصيل'))
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name=_('عنوان IP'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('التاريخ'))

    class Meta:
        verbose_name = _('سجل نشاط')
        verbose_name_plural = _('سجلات النشاط')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} — {self.get_action_display()} — {self.object_repr}'


class WhatsAppQueue(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone = models.CharField(max_length=30, verbose_name=_('رقم الهاتف'))
    message = models.TextField(verbose_name=_('الرسالة'))
    country_code = models.CharField(max_length=10, blank=True, verbose_name=_('رمز الدولة'))
    sent = models.BooleanField(default=False, verbose_name=_('تم الإرسال'))
    attempts = models.PositiveIntegerField(default=0, verbose_name=_('عدد المحاولات'))
    last_error = models.TextField(blank=True, verbose_name=_('آخر خطأ'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('تاريخ الإنشاء'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('آخر تحديث'))

    class Meta:
        verbose_name = _('رسالة واتساب معلقة')
        verbose_name_plural = _('رسائل واتساب معلقة')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.phone} — {"✓" if self.sent else "✗"} — {self.attempts} attempts'


MESSAGE_TEMPLATE_KEYS = [
    ('login_success', 'رسالة تسجيل الدخول الناجح'),
    ('otp_login', 'رمز الدخول عبر واتساب'),
    ('otp_forgot_password', 'رمز استعادة كلمة المرور'),
    ('payment_confirmation', 'تأكيد استلام دفعة'),
    ('debt_reminder', 'تذكير بمبلغ مستحق'),
    ('statement_caption', 'كشف حساب واتساب'),
    ('case_update', 'تحديث على القضية'),
    ('case_status_change', 'تغيير حالة القضية'),
    ('session_reminder', 'تذكير بموعد جلسة'),
    ('session_new_lawyer', 'إشعار المحامي بجلسة جديدة'),
    ('whatsapp_test', 'رسالة اختبار الاتصال'),
]

MESSAGE_TEMPLATE_DEFAULTS = {
    'login_success': (
        'تم تسجيل الدخول بنجاح ✅\n\n'
        'مرحباً {user_name}\n\n'
        'تم تسجيل دخولك إلى نظام {office_name} بنجاح\n'
        'وقت تسجيل الدخول: {login_time}\n'
        'المستخدم: {username}\n'
        'الدور: {role}\n\n'
        'نتمنى لك يوم عمل مثمر 🌟\n'
        '{office_name}'
    ),
    'otp_login': (
        '🔑 رمز الدخول لنظام {office_name}\n\n'
        'رمز التحقق الخاص بك هو: *{otp}*\n\n'
        'صالح لمدة 5 دقائق فقط.\n'
        'لا تشارك هذا الرمز مع أي شخص.\n\n'
        '{office_name}'
    ),
    'otp_forgot_password': (
        '🔒 استعادة كلمة المرور — {office_name}\n\n'
        'رمز إعادة تعيين كلمة المرور: *{otp}*\n\n'
        'صالح لمدة 5 دقائق فقط.\n'
        'إذا لم تطلب ذلك، تجاهل هذه الرسالة.\n\n'
        '{office_name}'
    ),
    'payment_confirmation': (
        'مرحباً {client_name}\n\n'
        '✅ تم استلام دفعة جديدة بنجاح\n\n'
        '📄 فاتورة رقم: {invoice_number}\n'
        '💰 المبلغ المدفوع: {amount} {currency}\n'
        '🏦 طريقة الدفع: {payment_method}\n'
        '📅 التاريخ: {payment_date}\n\n'
        '🏢 {office_name}'
    ),
    'debt_reminder': (
        'مكتب {office_name} للمحاماة\n\n'
        'السيد/ة {client_name} المحترم/ة\n\n'
        'نود تذكيركم بأنه يوجد مبلغ مستحق عليكم بقيمة '
        '*{amount} {currency}*\n\n'
        'يرجى السداد في أقرب وقت.\n\n'
        'نشكركم على تعاونكم مع مكتب {office_name}.'
    ),
    'statement_caption': (
        '📋 كشف حساب — {client_name}\n'
        '💰 إجمالي الأتعاب: {total_agreed} {currency}\n'
        '📤 المدفوع: {total_paid} {currency}\n'
        '{status_icon} المتبقي: {remaining} {currency}\n'
        '🕐 {office_name}'
    ),
    'case_update': (
        'مرحباً {client_name} 👋\n\n'
        'تحديث جديد على قضيتك{important_tag} 📋\n\n'
        '📁 القضية: {case_title}\n'
        '📝 التحديث:\n{update_text}\n\n'
        'لمزيد من التفاصيل تواصل مع مكتبنا.\n'
        '— {office_name}'
    ),
    'case_status_change': (
        'مرحباً {client_name} 👋\n\n'
        'تم تحديث حالة قضيتك 📋\n\n'
        '📁 القضية: {case_title}\n'
        '🔄 الحالة الجديدة: {new_status}\n\n'
        'لمزيد من التفاصيل تواصل مع مكتبنا.\n'
        '— {office_name}'
    ),
    'session_reminder': (
        '⚖️ تذكير بجلسة — {level_label}\n\n'
        'مرحباً {lawyer_name}،\n\n'
        '📋 القضية: {case_title}\n'
        '📅 التاريخ: {date}\n'
        '🕐 الوقت: {time}\n'
        '🏛️ المحكمة: {court}\n'
        '{court_room_line}'
        '{session_type_line}'
        '\nيرجى الحضور في الموعد المحدد.\n\n'
        '🏢 {office_name}'
    ),
    'session_new_lawyer': (
        '⚖️ {header}\n\n'
        'مرحباً {lawyer_name}،\n\n'
        '📋 القضية: {case_title}\n'
        '{session_number_line}'
        '📅 التاريخ: {date}\n'
        '🕐 الوقت: {time}\n'
        '🏛️ المحكمة: {court}\n'
        '{court_room_line}'
        '{session_type_line}'
        '\nيرجى الحضور في الموعد المحدد.\n\n'
        '🏢 {office_name}'
    ),
    'whatsapp_test': (
        'رسالة اختبار من {office_name} — '
        'إذا وصلتك هذه الرسالة فالاتصال يعمل بنجاح. ✅\n\n'
        '{office_name}'
    ),
}


class MessageTemplate(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    key = models.CharField(max_length=50, unique=True, choices=MESSAGE_TEMPLATE_KEYS, verbose_name=_('مفتاح الرسالة'))
    label = models.CharField(max_length=200, verbose_name=_('اسم الرسالة'))
    body = models.TextField(verbose_name=_('نص الرسالة'))
    description = models.TextField(blank=True, verbose_name=_('شرح المتغيرات المتاحة'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('آخر تعديل'))

    class Meta:
        verbose_name = _('قالب رسالة')
        verbose_name_plural = _('قوالب الرسائل')
        ordering = ['key']

    def __str__(self):
        return self.label

    @classmethod
    def get_template(cls, key):
        """Return the user-customized body, or the default if not customized."""
        try:
            return cls.objects.get(key=key).body
        except cls.DoesNotExist:
            return MESSAGE_TEMPLATE_DEFAULTS.get(key, '')

    @classmethod
    def render(cls, key, **kwargs):
        """Render a message template with the given variables."""
        tpl = cls.get_template(key)
        try:
            return tpl.format(**kwargs)
        except (KeyError, IndexError):
            return tpl


VARIABLE_DESCRIPTIONS = {
    'login_success': '{user_name} = اسم المستخدم، {office_name} = اسم المكتب، {login_time} = وقت الدخول، {username} = اسم المستخدم للنظام، {role} = الدور',
    'otp_login': '{office_name} = اسم المكتب، {otp} = رمز التحقق',
    'otp_forgot_password': '{office_name} = اسم المكتب، {otp} = رمز التحقق',
    'payment_confirmation': '{client_name} = اسم العميل، {invoice_number} = رقم الفاتورة، {amount} = المبلغ، {currency} = العملة، {payment_method} = طريقة الدفع، {payment_date} = التاريخ، {office_name} = اسم المكتب',
    'debt_reminder': '{client_name} = اسم العميل، {amount} = المبلغ المستحق، {currency} = العملة، {office_name} = اسم المكتب',
    'statement_caption': '{client_name} = اسم العميل، {total_agreed} = إجمالي الأتعاب، {total_paid} = المدفوع، {remaining} = المتبقي، {currency} = العملة، {status_icon} = أيقونة الحالة، {office_name} = اسم المكتب',
    'case_update': '{client_name} = اسم العميل، {case_title} = عنوان القضية، {update_text} = نص التحديث، {important_tag} = علامة مهم، {office_name} = اسم المكتب',
    'case_status_change': '{client_name} = اسم العميل، {case_title} = عنوان القضية، {new_status} = الحالة الجديدة، {office_name} = اسم المكتب',
    'session_reminder': '{lawyer_name} = اسم المحامي، {case_title} = القضية، {date} = التاريخ، {time} = الوقت، {court} = المحكمة، {court_room_line} = القاعة، {session_type_line} = نوع الجلسة، {level_label} = مستوى التذكير، {office_name} = اسم المكتب',
    'session_new_lawyer': '{lawyer_name} = اسم المحامي، {header} = العنوان، {case_title} = القضية، {session_number_line} = رقم الجلسة، {date} = التاريخ، {time} = الوقت، {court} = المحكمة، {court_room_line} = القاعة، {session_type_line} = نوع الجلسة، {office_name} = اسم المكتب',
    'whatsapp_test': '{office_name} = اسم المكتب',
}


class Employee(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, verbose_name=_('الاسم'))
    phone = models.CharField(max_length=30, verbose_name=_('رقم الهاتف'))
    phone_secondary = models.CharField(max_length=30, blank=True, verbose_name=_('رقم هاتف إضافي'))
    job_title = models.CharField(max_length=200, verbose_name=_('المسمى الوظيفي'))
    hire_date = models.DateField(verbose_name=_('تاريخ التعيين'))
    salary = models.DecimalField(max_digits=12, decimal_places=3, default=0, verbose_name=_('الراتب'))
    notes = models.TextField(blank=True, verbose_name=_('ملاحظات'))
    is_active = models.BooleanField(default=True, verbose_name=_('نشط'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('تاريخ الإنشاء'))

    class Meta:
        verbose_name = _('موظف')
        verbose_name_plural = _('الموظفون')
        ordering = ['-created_at']

    def __str__(self):
        return self.name
