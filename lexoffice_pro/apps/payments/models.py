import uuid

from django.conf import settings
from django.db import models


class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'نقدي'),
        ('bank_transfer', 'تحويل بنكي'),
        ('check', 'شيك'),
        ('credit_card', 'بطاقة ائتمان'),
        ('online', 'دفع إلكتروني'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client = models.ForeignKey(
        'clients.Client',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='payments',
        verbose_name='العميل',
    )
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments',
        verbose_name='القضية',
    )
    invoice = models.ForeignKey(
        'invoices.Invoice',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments',
        verbose_name='الفاتورة',
    )
    amount = models.DecimalField(max_digits=14, decimal_places=3, verbose_name='المبلغ')
    payment_date = models.DateField(verbose_name='تاريخ الدفع')
    payment_method = models.CharField(
        max_length=32,
        choices=PAYMENT_METHOD_CHOICES,
        verbose_name='طريقة الدفع',
    )
    description = models.CharField(max_length=500, blank=True, verbose_name='وصف الدفعة')
    reference_number = models.CharField(max_length=120, blank=True, verbose_name='رقم المرجع')
    notes = models.TextField(blank=True, verbose_name='ملاحظات')
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='payments_received',
        verbose_name='استلم بواسطة',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ التسجيل')

    class Meta:
        verbose_name = 'دفعة'
        verbose_name_plural = 'المدفوعات'
        ordering = ['-payment_date', '-created_at']
        indexes = [
            models.Index(fields=['payment_date'], name='idx_payment_date'),
            models.Index(fields=['payment_method'], name='idx_payment_method'),
            models.Index(fields=['client', 'payment_date'], name='idx_payment_client_date'),
        ]

    def __str__(self):
        label = self.invoice.invoice_number if self.invoice else str(self.client)
        return f'{label} — {self.amount}'


class Receipt(models.Model):
    payment = models.OneToOneField(
        Payment,
        on_delete=models.CASCADE,
        related_name='receipt',
        primary_key=True,
        verbose_name='الدفعة',
    )
    receipt_number = models.CharField(max_length=40, unique=True, verbose_name='رقم الإيصال')
    issued_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإصدار')

    class Meta:
        verbose_name = 'إيصال'
        verbose_name_plural = 'الإيصالات'
        ordering = ['-issued_at']

    def __str__(self):
        return self.receipt_number
