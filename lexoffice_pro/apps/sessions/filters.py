import django_filters

from .models import CourtSession


class SessionFilter(django_filters.FilterSet):
    scheduled_date__gte = django_filters.DateFilter(field_name='scheduled_date', lookup_expr='gte')
    scheduled_date__lte = django_filters.DateFilter(field_name='scheduled_date', lookup_expr='lte')
    session_type = django_filters.ChoiceFilter(choices=CourtSession.SESSION_TYPE_CHOICES)
    result = django_filters.ChoiceFilter(choices=CourtSession.RESULT_CHOICES)
    case = django_filters.UUIDFilter(field_name='case')

    class Meta:
        model = CourtSession
        fields = [
            'case',
            'session_type',
            'result',
            'court_name',
            'attending_lawyer',
            'scheduled_date__gte',
            'scheduled_date__lte',
        ]
