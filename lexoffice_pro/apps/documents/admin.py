from django.contrib import admin

from .models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'document_type',
        'case',
        'client',
        'document_date',
        'is_confidential',
        'uploaded_by',
        'created_at',
    )
    list_filter = ('document_type', 'is_confidential', 'is_signed', 'created_at')
    search_fields = ('title', 'description', 'file_type')
    readonly_fields = ('id', 'file_size', 'file_type', 'created_at')
    raw_id_fields = ('case', 'client', 'uploaded_by')
    date_hierarchy = 'created_at'
