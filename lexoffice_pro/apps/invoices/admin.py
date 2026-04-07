from django.contrib import admin

from .models import Invoice, InvoiceItem


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 0


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = (
        'invoice_number',
        'client',
        'status',
        'invoice_date',
        'due_date',
        'total',
        'paid_amount',
        'created_at',
    )
    list_filter = ('status', 'invoice_date')
    search_fields = ('invoice_number', 'notes')
    readonly_fields = ('id', 'subtotal', 'tax_amount', 'total', 'paid_amount', 'created_at')
    raw_id_fields = ('client', 'case', 'created_by')
    inlines = [InvoiceItemInline]
    date_hierarchy = 'invoice_date'


@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):
    list_display = ('invoice', 'description', 'quantity', 'unit_price', 'total')
    raw_id_fields = ('invoice',)
