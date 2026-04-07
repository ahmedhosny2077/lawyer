import os

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Document

ALLOWED_EXTENSIONS = {
    '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
    '.jpg', '.jpeg', '.png', '.gif', '.webp',
    '.txt', '.csv', '.rtf', '.odt', '.ods',
}
MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = (
            'id',
            'title',
            'document_type',
            'case',
            'client',
            'file',
            'file_size',
            'file_type',
            'description',
            'document_date',
            'expiry_date',
            'is_confidential',
            'is_signed',
            'tags',
            'version',
            'uploaded_by',
            'created_at',
        )
        read_only_fields = (
            'id',
            'file_size',
            'file_type',
            'uploaded_by',
            'created_at',
        )

    def validate_file(self, value):
        if value:
            ext = os.path.splitext(value.name)[1].lower()
            if ext not in ALLOWED_EXTENSIONS:
                raise serializers.ValidationError(
                    f'نوع الملف غير مسموح ({ext}). الأنواع المسموحة: {", ".join(sorted(ALLOWED_EXTENSIONS))}'
                )
            if value.size > MAX_FILE_SIZE_BYTES:
                raise serializers.ValidationError('حجم الملف يتجاوز الحد المسموح (20 ميجابايت)')
        return value


class DocumentListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = (
            'id',
            'title',
            'document_type',
            'case',
            'client',
            'file_size',
            'file_type',
            'document_date',
            'is_confidential',
            'created_at',
        )
