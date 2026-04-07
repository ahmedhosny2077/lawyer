from django import forms

from .models import Client, ClientContact

_tw = (
    'w-full px-4 py-3 bg-white dark:bg-slate-900 border-2 border-slate-200 dark:border-slate-600 '
    'rounded-xl text-sm text-slate-900 dark:text-slate-100 placeholder-slate-400 '
    'focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 dark:focus:border-blue-400 '
    'outline-none transition-all duration-200'
)
_tw_select = (
    'w-full px-4 py-3 bg-white dark:bg-slate-900 border-2 border-slate-200 dark:border-slate-600 '
    'rounded-xl text-sm text-slate-900 dark:text-slate-100 '
    'focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 dark:focus:border-blue-400 '
    'outline-none transition-all duration-200 appearance-none'
)
_tailwind = _tw
_tailwind_select = _tw_select


class ClientForm(forms.ModelForm):
    """نموذج العميل للواجهة الأمامية؛ رقم العميل يُولَّد تلقائياً عند الإنشاء."""

    class Meta:
        model = Client
        fields = [
            'client_type',
            'first_name',
            'last_name',
            'national_id',
            'company_name',
            'commercial_register',
            'tax_number',
            'email',
            'phone',
            'phone_secondary',
            'whatsapp',
            'country',
            'governorate',
            'area',
            'address_details',
            'status',
            'balance',
            'credit_limit',
            'notes',
            'tags',
            'assigned_lawyer',
            'office_lawyer',
        ]
        widgets = {
            'client_type': forms.Select(attrs={'class': _tailwind_select}),
            'first_name': forms.TextInput(attrs={'class': _tailwind}),
            'last_name': forms.TextInput(attrs={'class': _tailwind}),
            'national_id': forms.TextInput(attrs={'class': _tailwind}),
            'company_name': forms.TextInput(attrs={'class': _tailwind}),
            'commercial_register': forms.TextInput(attrs={'class': _tailwind}),
            'tax_number': forms.TextInput(attrs={'class': _tailwind}),
            'email': forms.EmailInput(attrs={'class': _tailwind}),
            'phone': forms.TextInput(attrs={'class': _tailwind}),
            'phone_secondary': forms.TextInput(attrs={'class': _tailwind}),
            'whatsapp': forms.TextInput(attrs={'class': _tailwind}),
            'country': forms.TextInput(attrs={'class': _tailwind}),
            'governorate': forms.TextInput(attrs={'class': _tailwind}),
            'area': forms.TextInput(attrs={'class': _tailwind}),
            'address_details': forms.Textarea(attrs={'class': _tailwind, 'rows': 3}),
            'status': forms.Select(attrs={'class': _tailwind_select}),
            'balance': forms.NumberInput(attrs={'class': _tailwind, 'step': '0.001'}),
            'credit_limit': forms.NumberInput(attrs={'class': _tailwind, 'step': '0.001'}),
            'notes': forms.Textarea(attrs={'class': _tailwind, 'rows': 4}),
            'tags': forms.Textarea(attrs={'class': _tailwind, 'rows': 2}),
            'assigned_lawyer': forms.Select(attrs={'class': _tailwind_select}),
            'office_lawyer': forms.Select(attrs={'class': _tailwind_select}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        required_fields = {'first_name', 'last_name', 'phone', 'national_id', 'whatsapp', 'client_type', 'country', 'governorate', 'area'}
        for field_name, field in self.fields.items():
            if field_name in required_fields:
                field.required = True
            else:
                field.required = False
        from apps.settings_app.models import Lawyer
        self.fields['office_lawyer'].queryset = Lawyer.objects.filter(is_active=True).order_by('name')

    def clean_balance(self):
        return self.cleaned_data.get('balance') or 0

    def clean_credit_limit(self):
        return self.cleaned_data.get('credit_limit') or 0


class ClientAdminForm(ClientForm):
    """نموذج المشرف: يتضمن حقل المُنشئ؛ رقم العميل يُعرض للقراءة فقط بعد الحفظ."""

    class Meta(ClientForm.Meta):
        fields = ClientForm.Meta.fields + ['created_by']
        widgets = {
            **ClientForm.Meta.widgets,
            'created_by': forms.Select(attrs={'class': _tailwind_select}),
        }


class ClientContactForm(forms.ModelForm):
    class Meta:
        model = ClientContact
        fields = ['client', 'name', 'position', 'phone', 'email', 'is_primary']
        widgets = {
            'client': forms.Select(attrs={'class': _tailwind_select}),
            'name': forms.TextInput(attrs={'class': _tailwind}),
            'position': forms.TextInput(attrs={'class': _tailwind}),
            'phone': forms.TextInput(attrs={'class': _tailwind}),
            'email': forms.EmailInput(attrs={'class': _tailwind}),
            'is_primary': forms.CheckboxInput(attrs={'class': 'rounded border-gray-300'}),
        }
