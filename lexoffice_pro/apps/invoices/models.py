import uuid
from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Sum


class Invoice(models.Model):
    STATUS_CHOICES = [
        ('draft', 'مسودة'),
        ('sent', 'مرسلة'),
        ('paid', 'مدفوعة بالكامل'),
        ('partial', 'مدفوعة جزئياً'),
        ('overdue', 'متأخرة'),
        ('cancelled', 'ملغاة'),
        ('refunded', 'مستردة'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice_number = models.CharField(max_length=40, unique=True, verbose_name='رقم الفاتورة')
    client = models.ForeignKey(
        'clients.Client',
        on_delete=models.PROTECT,
        related_name='invoices',
        verbose_name='العميل',
    )
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invoices',
        verbose_name='القضية',
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name='الحالة',
    )
    invoice_date = models.DateField(verbose_name='تاريخ الفاتورة')
    due_date = models.DateField(verbose_name='تاريخ الاستحقاق')
    subtotal = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal('0'), verbose_name='المجموع الفرعي')
    discount_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('0'),
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('100'))],
        verbose_name='نسبة الخصم %',
    )
    tax_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('0'),
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('100'))],
        verbose_name='نسبة الضريبة %',
    )
    tax_amount = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal('0'), verbose_name='مبلغ الضريبة')
    total = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal('0'), verbose_name='الإجمالي')
    paid_amount = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal('0'), verbose_name='المبلغ المدفوع')
    notes = models.TextField(blank=True, verbose_name='ملاحظات')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_invoices',
        verbose_name='أنشئت بواسطة',
    )

    class Meta:
        verbose_name = 'فاتورة'
        verbose_name_plural = 'الفواتير'
        ordering = ['-invoice_date', '-created_at']
        indexes = [
            models.Index(fields=['status'], name='idx_invoice_status'),
            models.Index(fields=['due_date'], name='idx_invoice_due_date'),
            models.Index(fields=['status', 'due_date'], name='idx_invoice_status_due'),
            models.Index(fields=['client', 'status'], name='idx_invoice_client_status'),
            models.Index(fields=['invoice_date'], name='idx_invoice_date'),
        ]

    def __str__(self):
        return self.invoice_number

    def get_absolute_url(self):
        from django.urls import reverse

        return reverse('invoices:detail', kwargs={'pk': self.pk})

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        recalculate_invoice_totals(self)

    @property
    def remaining_amount(self) -> Decimal:
        total = self.total or Decimal('0')
        paid = self.paid_amount or Decimal('0')
        diff = total - paid
        return diff if diff > 0 else Decimal('0')


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='الفاتورة',
    )
    description = models.CharField(max_length=500, verbose_name='الوصف')
    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=Decimal('1'),
        validators=[MinValueValidator(Decimal('0'))],
        verbose_name='الكمية',
    )
    unit_price = models.DecimalField(
        max_digits=14,
        decimal_places=3,
        default=Decimal('0'),
        validators=[MinValueValidator(Decimal('0'))],
        verbose_name='سعر الوحدة',
    )
    total = models.DecimalField(
        max_digits=14,
        decimal_places=3,
        default=Decimal('0'),
        verbose_name='الإجمالي',
    )

    class Meta:
        verbose_name = 'بند فاتورة'
        verbose_name_plural = 'بنود الفاتورة'
        ordering = ['id']

    def __str__(self):
        return f'{self.invoice.invoice_number}: {self.description[:40]}'

    def save(self, *args, **kwargs):
        q = self.quantity or Decimal('0')
        p = self.unit_price or Decimal('0')
        self.total = (q * p).quantize(Decimal('0.001'))
        super().save(*args, **kwargs)
        recalculate_invoice_totals(self.invoice)


def recalculate_invoice_totals(invoice: Invoice) -> None:
    if not invoice.pk:
        return
    subtotal = invoice.items.aggregate(s=Sum('total'))['s'] or Decimal('0')
    discount = invoice.discount_percent or Decimal('0')
    after_discount = subtotal * (Decimal('1') - discount / Decimal('100'))
    tax_pct = invoice.tax_percent or Decimal('0')
    tax_amount = (after_discount * (tax_pct / Decimal('100'))).quantize(Decimal('0.001'))
    total = (after_discount + tax_amount).quantize(Decimal('0.001'))
    Invoice.objects.filter(pk=invoice.pk).update(
        subtotal=subtotal.quantize(Decimal('0.001')),
        tax_amount=tax_amount,
        total=total,
    )
