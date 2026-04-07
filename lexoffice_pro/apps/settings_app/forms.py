from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import CaseCategory, CourtList, Employee, InvoiceTemplate, Lawyer, OfficeSettings, SessionType

User = get_user_model()


class AppSettingsForm(forms.ModelForm):
    class Meta:
        model = OfficeSettings
        fields = (
            # بيانات المكتب
            'office_name', 'office_name_en', 'office_logo', 'phone', 'email',
            'address', 'address_en',
            # الضريبة والعملة
            'tax_number', 'tax_rate', 'currency',
            'currency_symbol', 'show_currency_in_invoice',
            # العرض والواجهة
            'default_language', 'booking_buffer_minutes', 'ui_zoom',
            'sidebar_style', 'date_format', 'time_format', 'records_per_page',
            # الشريط الجانبي
            'sidebar_bg_color', 'sidebar_bg_color_dark',
            'sidebar_text_color', 'sidebar_text_color_dark',
            'sidebar_font_size', 'sidebar_icon_size',
            'sidebar_show_logo_text', 'sidebar_show_user_email', 'sidebar_show_user_role',
            'sidebar_active_color', 'sidebar_hover_opacity', 'sidebar_border_radius',
            'sidebar_collapsed_default',
            # التنبيهات
            'enable_email_notifications', 'enable_session_reminders',
            'session_reminder_days', 'enable_invoice_due_alerts',
            'invoice_due_alert_days', 'enable_case_deadline_alerts',
            # الأمان
            'session_timeout_minutes', 'enable_two_factor',
            'max_login_attempts', 'password_min_length',
            # المستندات والترقيم
            'max_file_upload_mb', 'allowed_file_types',
            'auto_generate_invoice_number', 'invoice_number_prefix',
            'auto_generate_case_number', 'case_number_prefix',
        )
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
            'address_en': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != 'office_name':
                field.required = False

    def clean_tax_rate(self):
        val = self.cleaned_data.get('tax_rate')
        return val if val is not None else 0

    def clean_booking_buffer_minutes(self):
        val = self.cleaned_data.get('booking_buffer_minutes')
        return val if val is not None else 15

    def clean_ui_zoom(self):
        val = self.cleaned_data.get('ui_zoom')
        return val if val is not None else 100

    def clean_records_per_page(self):
        val = self.cleaned_data.get('records_per_page')
        return val if val is not None else 20

    def clean_session_reminder_days(self):
        val = self.cleaned_data.get('session_reminder_days')
        return val if val is not None else 3

    def clean_invoice_due_alert_days(self):
        val = self.cleaned_data.get('invoice_due_alert_days')
        return val if val is not None else 7

    def clean_session_timeout_minutes(self):
        val = self.cleaned_data.get('session_timeout_minutes')
        return val if val is not None else 60

    def clean_max_login_attempts(self):
        val = self.cleaned_data.get('max_login_attempts')
        return val if val is not None else 5

    def clean_password_min_length(self):
        val = self.cleaned_data.get('password_min_length')
        return val if val is not None else 8

    def clean_max_file_upload_mb(self):
        val = self.cleaned_data.get('max_file_upload_mb')
        return val if val is not None else 10

    def clean_sidebar_hover_opacity(self):
        val = self.cleaned_data.get('sidebar_hover_opacity')
        return val if val is not None else 8


class InvoiceSettingsForm(forms.ModelForm):
    class Meta:
        model = OfficeSettings
        fields = (
            'invoice_header', 'invoice_footer', 'show_logo_in_invoice',
            'show_tax_in_invoice',
        )
        widgets = {
            'invoice_header': forms.Textarea(attrs={'rows': 4}),
            'invoice_footer': forms.Textarea(attrs={'rows': 4}),
        }


class WorkingHoursForm(forms.ModelForm):
    class Meta:
        model = OfficeSettings
        fields = ('work_start_time', 'work_end_time')
        widgets = {
            'work_start_time': forms.TimeInput(attrs={'type': 'time'}),
            'work_end_time': forms.TimeInput(attrs={'type': 'time'}),
        }


class BackupSettingsForm(forms.ModelForm):
    class Meta:
        model = OfficeSettings
        fields = ('auto_backup_enabled', 'backup_interval_hours')


class WhatsAppSettingsForm(forms.ModelForm):
    class Meta:
        model = OfficeSettings
        fields = (
            'whatsapp_enabled', 'whatsapp_provider', 'whatsapp_api_token',
            'whatsapp_instance_id', 'whatsapp_custom_api_url',
            'whatsapp_country_code', 'whatsapp_send_invoice_pdf',
            'whatsapp_auto_reminder', 'whatsapp_reminder_timing',
            'whatsapp_reminder_template',
        )
        widgets = {
            'whatsapp_api_token': forms.PasswordInput(render_value=True),
            'whatsapp_reminder_template': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['whatsapp_api_token'].required = False
        self.fields['whatsapp_instance_id'].required = False
        self.fields['whatsapp_custom_api_url'].required = False
        self.fields['whatsapp_reminder_timing'].required = False
        self.fields['whatsapp_reminder_template'].required = False


class LicenseForm(forms.ModelForm):
    class Meta:
        model = OfficeSettings
        fields = ('license_key',)


class InvoiceTemplateForm(forms.ModelForm):
    class Meta:
        model = InvoiceTemplate
        fields = ('name', 'header_text', 'footer_text', 'logo', 'is_default')


class CourtListForm(forms.ModelForm):
    class Meta:
        model = CourtList
        fields = ('name', 'court_type', 'address', 'phone', 'is_active')


class LawyerForm(forms.ModelForm):
    class Meta:
        model = Lawyer
        fields = ('name', 'phone', 'email', 'specialization', 'is_active')


class CaseCategoryForm(forms.ModelForm):
    class Meta:
        model = CaseCategory
        fields = ('name', 'slug', 'color', 'is_active')


class SessionTypeForm(forms.ModelForm):
    class Meta:
        model = SessionType
        fields = ('name', 'color', 'is_active')


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ('name', 'phone', 'phone_secondary', 'job_title', 'hire_date', 'salary', 'notes')
        widgets = {
            'hire_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


class UserCreateForm(UserCreationForm):
    class Meta:
        model = User
        fields = (
            'username', 'first_name', 'last_name', 'email',
            'phone', 'role', 'specialization', 'bar_number',
            'is_staff', 'is_active',
        )


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'is_staff', 'is_active')
