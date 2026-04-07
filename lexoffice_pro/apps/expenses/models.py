import uuid

from django.conf import settings
from django.db import models
from django.utils.text import get_valid_filename


def expense_receipt_upload_to(instance, filename):
    safe = get_valid_filename(filename)
    eid = instance.expense_id or 'new'
    return f'expenses/receipts/{eid}/{safe}'


class ExpenseCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150, verbose_name='الاسم')
    description = models.TextField(blank=True, verbose_name='الوصف')
    is_active = models.BooleanField(default=True, verbose_name='نشط')

    class Meta:
        verbose_name = 'تصنيف مصروف'
        verbose_name_plural = 'تصنيفات المصروفات'
        ordering = ['name']

    def __str__(self):
        return self.name


class Expense(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        ExpenseCategory,
        on_delete=models.PROTECT,
        related_name='expenses',
        verbose_name='التصنيف',
    )
    title = models.CharField(max_length=300, verbose_name='العنوان')
    amount = models.DecimalField(max_digits=14, decimal_places=3, verbose_name='المبلغ')
    expense_date = models.DateField(verbose_name='تاريخ المصروف')
    description = models.TextField(blank=True, verbose_name='الوصف')
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='expenses',
        verbose_name='القضية',
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='expenses_approved',
        verbose_name='اعتمد بواسطة',
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='expenses_created',
        verbose_name='أنشئ بواسطة',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')

    class Meta:
        verbose_name = 'مصروف'
        verbose_name_plural = 'المصروفات'
        ordering = ['-expense_date', '-created_at']
        indexes = [
            models.Index(fields=['-expense_date', '-created_at'], name='idx_expense_date'),
            models.Index(fields=['category'], name='idx_expense_category'),
            models.Index(fields=['case'], name='idx_expense_case'),
        ]

    def __str__(self):
        return self.title


class ExpenseReceipt(models.Model):
    expense = models.ForeignKey(
        Expense,
        on_delete=models.CASCADE,
        related_name='receipt_files',
        verbose_name='المصروف',
    )
    file = models.FileField(upload_to=expense_receipt_upload_to, verbose_name='المرفق')
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الرفع')

    class Meta:
        verbose_name = 'مرفق مصروف'
        verbose_name_plural = 'مرفقات المصروفات'
        ordering = ['-uploaded_at']

    def __str__(self):
        return f'{self.expense.title} — {self.file.name}'
