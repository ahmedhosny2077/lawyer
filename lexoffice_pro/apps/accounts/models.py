from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid


class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'مدير النظام'),
        ('lawyer', 'محامي'),
        ('assistant', 'مساعد قانوني'),
        ('accountant', 'محاسب'),
        ('receptionist', 'موظف استقبال'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='assistant')
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bar_number = models.CharField(max_length=50, blank=True, verbose_name='رقم النقابة')
    specialization = models.CharField(max_length=100, blank=True, verbose_name='التخصص')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'مستخدم'
        verbose_name_plural = 'المستخدمون'

    def __str__(self):
        return f"{self.get_full_name()} - {self.get_role_display()}"

    def has_module_perm(self, module_code):
        if self.is_superuser or self.role == 'admin':
            return True
        return UserModulePermission.objects.filter(
            user=self, module=module_code, allowed=True,
        ).exists()

    def has_action_perm(self, module_code, action):
        if self.is_superuser or self.role == 'admin':
            return True
        perm = UserModulePermission.objects.filter(
            user=self, module=module_code,
        ).first()
        if not perm or not perm.allowed:
            return False
        field = f'can_{action}'
        return getattr(perm, field, False)

    def get_permissions_dict(self):
        all_fields = [f[0] for f in PERMISSION_FIELDS]
        if self.is_superuser or self.role == 'admin':
            full = {f: True for f in all_fields}
            full['allowed'] = True
            return {m[0]: dict(full) for m in MODULE_CHOICES}
        perms = {}
        for p in UserModulePermission.objects.filter(user=self):
            d = {'allowed': p.allowed}
            for f in all_fields:
                d[f] = getattr(p, f, False)
            perms[p.module] = d
        return perms

    def has_settings_tab_perm(self, tab_code):
        if self.is_superuser or self.role == 'admin':
            return True
        return UserSettingsTabPermission.objects.filter(
            user=self, tab=tab_code, allowed=True,
        ).exists()

    def get_settings_tabs_dict(self):
        if self.is_superuser or self.role == 'admin':
            return {t[0]: True for t in SETTINGS_TAB_CHOICES}
        perms = {}
        for p in UserSettingsTabPermission.objects.filter(user=self):
            perms[p.tab] = p.allowed
        return perms


MODULE_CHOICES = [
    ('dashboard', 'لوحة التحكم'),
    ('clients', 'العملاء'),
    ('cases', 'القضايا'),
    ('sessions', 'الجلسات'),
    ('calendar', 'التقويم'),
    ('documents', 'المستندات'),
    ('invoices', 'الفواتير'),
    ('payments', 'المدفوعات'),
    ('expenses', 'المصروفات'),
    ('reports', 'التقارير'),
    ('notifications', 'الإشعارات'),
    ('settings', 'الإعدادات'),
]


PERMISSION_FIELDS = [
    ('can_view', 'عرض'),
    ('can_create', 'إنشاء'),
    ('can_edit', 'تعديل'),
    ('can_delete', 'حذف'),
    ('can_export', 'تصدير'),
    ('can_import', 'استيراد'),
    ('can_print', 'طباعة'),
    ('can_send_whatsapp', 'إرسال واتساب'),
    ('can_send_email', 'إرسال بريد'),
    ('can_change_status', 'تغيير الحالة'),
    ('can_manage_attachments', 'إدارة المرفقات'),
    ('can_view_financial', 'عرض البيانات المالية'),
    ('can_assign', 'إسناد / توزيع'),
    ('can_approve', 'اعتماد / موافقة'),
    ('can_bulk_action', 'إجراءات جماعية'),
]


class UserModulePermission(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='module_permissions',
        verbose_name='المستخدم',
    )
    module = models.CharField(max_length=30, choices=MODULE_CHOICES, verbose_name='الوحدة')
    allowed = models.BooleanField(default=True, verbose_name='مسموح بالوصول')

    can_view = models.BooleanField(default=True, verbose_name='عرض')
    can_create = models.BooleanField(default=False, verbose_name='إنشاء')
    can_edit = models.BooleanField(default=False, verbose_name='تعديل')
    can_delete = models.BooleanField(default=False, verbose_name='حذف')
    can_export = models.BooleanField(default=False, verbose_name='تصدير')
    can_import = models.BooleanField(default=False, verbose_name='استيراد')
    can_print = models.BooleanField(default=False, verbose_name='طباعة')
    can_send_whatsapp = models.BooleanField(default=False, verbose_name='إرسال واتساب')
    can_send_email = models.BooleanField(default=False, verbose_name='إرسال بريد')
    can_change_status = models.BooleanField(default=False, verbose_name='تغيير الحالة')
    can_manage_attachments = models.BooleanField(default=False, verbose_name='إدارة المرفقات')
    can_view_financial = models.BooleanField(default=False, verbose_name='عرض البيانات المالية')
    can_assign = models.BooleanField(default=False, verbose_name='إسناد / توزيع')
    can_approve = models.BooleanField(default=False, verbose_name='اعتماد / موافقة')
    can_bulk_action = models.BooleanField(default=False, verbose_name='إجراءات جماعية')

    class Meta:
        verbose_name = 'صلاحية وحدة'
        verbose_name_plural = 'صلاحيات الوحدات'
        unique_together = ('user', 'module')
        ordering = ['module']

    def __str__(self):
        status = '✓' if self.allowed else '✗'
        return f'{self.user} — {self.get_module_display()} [{status}]'


SETTINGS_TAB_CHOICES = [
    ('app_settings', 'إعدادات البرنامج'),
    ('invoice_settings', 'إعدادات الفواتير'),
    ('cases_lawyers', 'القضايا والمحامين'),
    ('users', 'المستخدمون والصلاحيات'),
    ('dark_mode', 'الوضع الليلي'),
    ('switch_user', 'تبديل المستخدم'),
    ('change_password', 'تغيير كلمة المرور'),
    ('notifications', 'الإشعارات والتنبيهات'),
    ('whatsapp', 'واتساب'),
    ('message_templates', 'قوالب الرسائل'),
    ('license', 'الترخيص'),
    ('backup', 'النسخ الاحتياطي'),
    ('factory_reset', 'إعادة تعيين البيانات'),
    ('export_data', 'تصدير البيانات'),
    ('activity_log', 'سجل النشاط'),
    ('employees', 'الموظفون'),
]


class UserSettingsTabPermission(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='settings_tab_permissions',
        verbose_name='المستخدم',
    )
    tab = models.CharField(max_length=30, choices=SETTINGS_TAB_CHOICES, verbose_name='التبويب')
    allowed = models.BooleanField(default=True, verbose_name='مسموح بالوصول')

    class Meta:
        verbose_name = 'صلاحية تبويب إعدادات'
        verbose_name_plural = 'صلاحيات تبويبات الإعدادات'
        unique_together = ('user', 'tab')
        ordering = ['tab']

    def __str__(self):
        status = '✓' if self.allowed else '✗'
        return f'{self.user} — {self.get_tab_display()} [{status}]'
