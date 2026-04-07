from django import forms
from django.contrib.auth import get_user_model

from .models import Case, CaseUpdate

User = get_user_model()


class CaseForm(forms.ModelForm):
    class Meta:
        model = Case
        exclude = (
            'case_number',
            'opening_date',
            'created_at',
            'updated_at',
            'created_by',
            'lead_lawyer',
            'next_session_date',
            'hourly_rate',
            'judge_name',
        )
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'internal_notes': forms.Textarea(attrs={'rows': 3}),
            'outcome': forms.Textarea(attrs={'rows': 3}),
            'filing_date': forms.DateInput(attrs={'type': 'date'}),
            'closing_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.settings_app.models import CaseCategory, CourtList, Lawyer
        self.fields['office_lawyer'].queryset = Lawyer.objects.filter(is_active=True).order_by('name')
        self.fields['case_category'].queryset = CaseCategory.objects.filter(is_active=True).order_by('name')
        self.fields['court_ref'].queryset = CourtList.objects.filter(is_active=True).order_by('name')
        self.fields['team_members'].queryset = User.objects.filter(is_active=True).order_by(
            'first_name', 'last_name'
        )


class CaseUpdateForm(forms.ModelForm):
    class Meta:
        model = CaseUpdate
        fields = ('update_text', 'is_important')
        widgets = {
            'update_text': forms.Textarea(attrs={'rows': 3}),
        }
