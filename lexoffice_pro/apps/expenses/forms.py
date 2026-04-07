import os

from django import forms
from django.core.exceptions import ValidationError

from .models import Expense, ExpenseCategory, ExpenseReceipt

ALLOWED_RECEIPT_EXTENSIONS = {
    '.pdf', '.jpg', '.jpeg', '.png', '.gif', '.webp', '.doc', '.docx',
}
MAX_RECEIPT_SIZE_MB = 10


class ExpenseCategoryForm(forms.ModelForm):
    class Meta:
        model = ExpenseCategory
        fields = ('name', 'description', 'is_active')


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = (
            'category',
            'title',
            'amount',
            'expense_date',
            'description',
            'case',
            'approved_by',
        )


class ExpenseReceiptForm(forms.ModelForm):
    class Meta:
        model = ExpenseReceipt
        fields = ('file',)

    def clean_file(self):
        f = self.cleaned_data.get('file')
        if f:
            ext = os.path.splitext(f.name)[1].lower()
            if ext not in ALLOWED_RECEIPT_EXTENSIONS:
                raise ValidationError(
                    f'نوع الملف غير مسموح ({ext}). الأنواع المسموحة: '
                    f'{", ".join(sorted(ALLOWED_RECEIPT_EXTENSIONS))}'
                )
            if f.size > MAX_RECEIPT_SIZE_MB * 1024 * 1024:
                raise ValidationError(
                    f'حجم الملف يتجاوز الحد المسموح ({MAX_RECEIPT_SIZE_MB} ميجابايت)'
                )
        return f
