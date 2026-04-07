from rest_framework import viewsets

from .models import Payment
from .serializers import PaymentListSerializer, PaymentSerializer


class PaymentViewSet(viewsets.ModelViewSet):
    module_code = 'payments'
    queryset = Payment.objects.select_related('invoice', 'received_by').prefetch_related('receipt')
    filterset_fields = ['invoice', 'payment_method', 'payment_date']
    search_fields = ['reference_number', 'notes']
    ordering_fields = ['payment_date', 'created_at', 'amount']

    def get_serializer_class(self):
        if self.action == 'list':
            return PaymentListSerializer
        return PaymentSerializer

    def perform_create(self, serializer):
        serializer.save(received_by=self.request.user)
