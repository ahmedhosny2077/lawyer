from rest_framework import viewsets

from .models import Invoice
from .serializers import InvoiceListSerializer, InvoiceSerializer


class InvoiceViewSet(viewsets.ModelViewSet):
    module_code = 'invoices'
    queryset = Invoice.objects.select_related('client', 'case', 'created_by').prefetch_related('items')
    filterset_fields = ['status', 'client', 'case', 'invoice_date']
    search_fields = ['invoice_number', 'notes']
    ordering_fields = ['invoice_date', 'due_date', 'created_at', 'total']

    def get_serializer_class(self):
        if self.action == 'list':
            return InvoiceListSerializer
        return InvoiceSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
