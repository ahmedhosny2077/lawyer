from rest_framework import serializers

from .models import Payment, Receipt


class ReceiptSerializer(serializers.ModelSerializer):
    class Meta:
        model = Receipt
        fields = ('receipt_number', 'issued_at')
        read_only_fields = ('issued_at',)


class PaymentSerializer(serializers.ModelSerializer):
    receipt = ReceiptSerializer(read_only=True)

    class Meta:
        model = Payment
        fields = (
            'id',
            'invoice',
            'amount',
            'payment_date',
            'payment_method',
            'reference_number',
            'notes',
            'received_by',
            'created_at',
            'receipt',
        )
        read_only_fields = ('id', 'received_by', 'created_at')


class PaymentListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = (
            'id',
            'invoice',
            'amount',
            'payment_date',
            'payment_method',
            'created_at',
        )
