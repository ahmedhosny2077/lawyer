from rest_framework import serializers

from .models import Invoice, InvoiceItem


class InvoiceItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceItem
        fields = ('id', 'description', 'quantity', 'unit_price', 'total')
        read_only_fields = ('id', 'total')


class InvoiceSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True, read_only=True)
    remaining_amount = serializers.ReadOnlyField()

    class Meta:
        model = Invoice
        fields = (
            'id',
            'invoice_number',
            'client',
            'case',
            'status',
            'invoice_date',
            'due_date',
            'subtotal',
            'discount_percent',
            'tax_percent',
            'tax_amount',
            'total',
            'paid_amount',
            'remaining_amount',
            'notes',
            'created_at',
            'created_by',
            'items',
        )
        read_only_fields = (
            'id',
            'invoice_number',
            'subtotal',
            'tax_amount',
            'total',
            'paid_amount',
            'created_at',
            'created_by',
        )


class InvoiceListSerializer(serializers.ModelSerializer):
    remaining_amount = serializers.ReadOnlyField()

    class Meta:
        model = Invoice
        fields = (
            'id',
            'invoice_number',
            'client',
            'case',
            'status',
            'invoice_date',
            'due_date',
            'total',
            'paid_amount',
            'remaining_amount',
        )
