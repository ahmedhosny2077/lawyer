from django.contrib import admin

from .models import Payment, Receipt


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('invoice', 'amount', 'payment_date', 'payment_method', 'received_by', 'created_at')
    list_filter = ('payment_method', 'payment_date')
    search_fields = ('reference_number', 'notes', 'invoice__invoice_number')
    raw_id_fields = ('invoice', 'received_by')
    date_hierarchy = 'payment_date'


@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):
    list_display = ('receipt_number', 'payment', 'issued_at')
    search_fields = ('receipt_number',)
    raw_id_fields = ('payment',)
