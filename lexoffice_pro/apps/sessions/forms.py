from django import forms

from .models import CourtSession


class CourtSessionForm(forms.ModelForm):
    class Meta:
        model = CourtSession
        fields = [
            'case',
            'session_type_ref',
            'session_type',
            'scheduled_date',
            'scheduled_time',
            'actual_date',
            'court_name',
            'court_room',
            'judge_name',
            'result',
            'next_session_date',
            'notes',
            'ruling_details',
            'office_lawyer',
            'attending_lawyer',
            'reminder_days_before',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.settings_app.models import Lawyer, SessionType
        self.fields['session_type_ref'].queryset = SessionType.objects.filter(is_active=True).order_by('name')
        self.fields['session_type'].required = False
        self.fields['office_lawyer'].queryset = Lawyer.objects.filter(is_active=True).order_by('name')
        self.fields['office_lawyer'].label = 'المحامي الحاضر'
        self.fields['attending_lawyer'].required = False
