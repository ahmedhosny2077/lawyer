from django import forms

from .models import Payment, Receipt


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = (
            'client',
            'case',
            'amount',
            'payment_date',
            'payment_method',
            'description',
            'reference_number',
            'notes',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.clients.models import Client
        self.fields['client'].queryset = Client.objects.order_by('first_name', 'last_name')
        self.fields['case'].required = False
        self.fields['description'].required = False
        self.fields['reference_number'].required = False
        self.fields['notes'].required = False

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount <= 0:
            raise forms.ValidationError('يجب أن يكون المبلغ أكبر من صفر.')
        return amount

    def clean(self):
        cleaned = super().clean()
        case = cleaned.get('case')
        client = cleaned.get('client')
        if case and client and case.client_id != client.pk:
            raise forms.ValidationError('القضية المحددة لا تتبع هذا العميل.')
        return cleaned


class ReceiptForm(forms.ModelForm):
    class Meta:
        model = Receipt
        fields = ('receipt_number',)
