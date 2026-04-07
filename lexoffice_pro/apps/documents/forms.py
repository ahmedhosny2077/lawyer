import os

from django import forms
from django.core.exceptions import ValidationError

from .models import Document

ALLOWED_DOCUMENT_EXTENSIONS = {
    '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
    '.jpg', '.jpeg', '.png', '.gif', '.webp',
    '.txt', '.csv', '.rtf', '.odt', '.ods',
}
MAX_FILE_SIZE_MB = 20


class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = (
            'title',
            'document_type',
            'case',
            'client',
            'file',
            'description',
            'document_date',
            'expiry_date',
            'is_confidential',
            'is_signed',
        )
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_file(self):
        f = self.cleaned_data.get('file')
        if f:
            ext = os.path.splitext(f.name)[1].lower()
            if ext not in ALLOWED_DOCUMENT_EXTENSIONS:
                raise ValidationError(
                    f'نوع الملف غير مسموح ({ext}). الأنواع المسموحة: '
                    f'{", ".join(sorted(ALLOWED_DOCUMENT_EXTENSIONS))}'
                )
            if f.size > MAX_FILE_SIZE_MB * 1024 * 1024:
                raise ValidationError(
                    f'حجم الملف يتجاوز الحد المسموح ({MAX_FILE_SIZE_MB} ميجابايت)'
                )
        return f
