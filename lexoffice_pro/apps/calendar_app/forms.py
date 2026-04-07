from django import forms

from .models import CalendarEvent

_tw = (
    'w-full px-4 py-3 bg-white dark:bg-slate-900 border-2 border-slate-200 dark:border-slate-600 '
    'rounded-xl text-sm text-slate-900 dark:text-slate-100 placeholder-slate-400 '
    'focus:ring-2 focus:ring-violet-500/20 focus:border-violet-500 dark:focus:border-violet-400 '
    'outline-none transition-all duration-200'
)
_tw_select = (
    'w-full px-4 py-3 bg-white dark:bg-slate-900 border-2 border-slate-200 dark:border-slate-600 '
    'rounded-xl text-sm text-slate-900 dark:text-slate-100 '
    'focus:ring-2 focus:ring-violet-500/20 focus:border-violet-500 dark:focus:border-violet-400 '
    'outline-none transition-all duration-200 appearance-none'
)


class CalendarEventForm(forms.ModelForm):
    class Meta:
        model = CalendarEvent
        fields = [
            'title', 'event_type', 'start_datetime', 'end_datetime',
            'all_day', 'description', 'location', 'case', 'client',
            'color', 'attendees', 'is_recurring', 'recurrence_rule',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': _tw, 'placeholder': 'أدخل عنوان الحدث...'}),
            'event_type': forms.Select(attrs={'class': _tw_select}),
            'start_datetime': forms.DateTimeInput(attrs={'class': _tw, 'type': 'datetime-local'}),
            'end_datetime': forms.DateTimeInput(attrs={'class': _tw, 'type': 'datetime-local'}),
            'all_day': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 rounded border-2 border-slate-300 text-violet-600 focus:ring-violet-500 cursor-pointer',
            }),
            'description': forms.Textarea(attrs={'class': _tw, 'rows': 4, 'placeholder': 'وصف الحدث وملاحظاتك...'}),
            'location': forms.TextInput(attrs={'class': _tw, 'placeholder': 'مكان الحدث'}),
            'case': forms.Select(attrs={'class': _tw_select}),
            'client': forms.Select(attrs={'class': _tw_select}),
            'color': forms.HiddenInput(),
            'attendees': forms.SelectMultiple(attrs={
                'class': _tw_select, 'size': '5',
            }),
            'is_recurring': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 rounded border-2 border-slate-300 text-violet-600 focus:ring-violet-500 cursor-pointer',
            }),
            'recurrence_rule': forms.TextInput(attrs={'class': _tw, 'placeholder': 'مثال: كل أسبوع'}),
        }

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('start_datetime')
        end = cleaned.get('end_datetime')
        if start and end and end < start:
            raise forms.ValidationError('تاريخ الانتهاء يجب أن يكون بعد تاريخ البداية.')
        return cleaned
