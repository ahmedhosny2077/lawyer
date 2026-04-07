from django.db import models
import uuid


class Client(models.Model):
    CLIENT_TYPE_CHOICES = [
        ('individual', 'فرد'),
        ('company', 'شركة'),
        ('government', 'جهة حكومية'),
    ]
    STATUS_CHOICES = [
        ('active', 'نشط'),
        ('inactive', 'غير نشط'),
        ('potential', 'عميل محتمل'),
        ('blacklisted', 'محظور'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client_number = models.CharField(max_length=20, unique=True, verbose_name='رقم العميل')
    client_type = models.CharField(max_length=20, choices=CLIENT_TYPE_CHOICES, default='individual')
    first_name = models.CharField(max_length=100, verbose_name='الاسم الأول')
    last_name = models.CharField(max_length=100, verbose_name='الاسم الأخير')
    national_id = models.CharField(max_length=50, verbose_name='رقم الهوية')
    company_name = models.CharField(max_length=200, blank=True, verbose_name='اسم الشركة')
    commercial_register = models.CharField(max_length=50, blank=True, verbose_name='السجل التجاري')
    tax_number = models.CharField(max_length=50, blank=True, verbose_name='الرقم الضريبي')
    email = models.EmailField(blank=True, verbose_name='البريد الإلكتروني')
    phone = models.CharField(max_length=20, verbose_name='رقم الهاتف')
    phone_secondary = models.CharField(max_length=20, blank=True, verbose_name='هاتف بديل')
    whatsapp = models.CharField(max_length=20, verbose_name='واتساب')
    country = models.CharField(max_length=100, default='الكويت', blank=True, verbose_name='الدولة')
    governorate = models.CharField(max_length=100, blank=True, verbose_name='المحافظة')
    area = models.CharField(max_length=100, blank=True, verbose_name='المنطقة')
    address_details = models.TextField(blank=True, verbose_name='تفاصيل العنوان')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    balance = models.DecimalField(max_digits=12, decimal_places=3, default=0, blank=True, verbose_name='الرصيد')
    credit_limit = models.DecimalField(max_digits=12, decimal_places=3, default=0, blank=True, verbose_name='حد الائتمان')
    notes = models.TextField(blank=True, verbose_name='ملاحظات')
    tags = models.JSONField(default=list, verbose_name='التصنيفات')
    assigned_lawyer = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='clients', verbose_name='المحامي المسؤول (مستخدم)')
    office_lawyer = models.ForeignKey(
        'settings_app.Lawyer', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='clients', verbose_name='المحامي المسؤول',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='created_clients')

    class Meta:
        verbose_name = 'عميل'
        verbose_name_plural = 'العملاء'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status'], name='idx_client_status'),
            models.Index(fields=['phone'], name='idx_client_phone'),
            models.Index(fields=['whatsapp'], name='idx_client_whatsapp'),
            models.Index(fields=['client_type', 'status'], name='idx_client_type_status'),
        ]

    def __str__(self):
        if self.client_type == 'individual':
            return f"{self.first_name} {self.last_name}"
        return self.company_name

    @property
    def full_name(self):
        if self.client_type == 'company':
            return self.company_name
        return f"{self.first_name} {self.last_name}"

    def save(self, *args, **kwargs):
        if not self.client_number:
            from django.db import transaction
            with transaction.atomic():
                last = (
                    Client.objects
                    .select_for_update()
                    .order_by('-client_number')
                    .values_list('client_number', flat=True)
                    .first()
                )
                if last:
                    try:
                        num = int(last.replace('CL', '')) + 1
                    except ValueError:
                        num = Client.objects.count() + 1
                else:
                    num = 1
                self.client_number = f"CL{num:05d}"
        super().save(*args, **kwargs)


class ClientContact(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='contacts')
    name = models.CharField(max_length=100, verbose_name='الاسم')
    position = models.CharField(max_length=100, blank=True, verbose_name='المنصب')
    phone = models.CharField(max_length=20, verbose_name='الهاتف')
    email = models.EmailField(blank=True, verbose_name='البريد')
    is_primary = models.BooleanField(default=False, verbose_name='جهة اتصال رئيسية')

    class Meta:
        verbose_name = 'جهة اتصال'
        verbose_name_plural = 'جهات الاتصال'

    def __str__(self):
        return f"{self.name} ({self.client})"
