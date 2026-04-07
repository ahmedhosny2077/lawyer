from django import forms

from .models import Invoice, InvoiceItem


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = (
            'invoice_number',
            'client',
            'case',
            'status',
            'invoice_date',
            'due_date',
            'discount_percent',
            'tax_percent',
            'notes',
        )


class InvoiceItemForm(forms.ModelForm):
    class Meta:
        model = InvoiceItem
        fields = ('description', 'quantity', 'unit_price')
