import django_filters
from django.db.models import Q

from .models import Case, CaseUpdate


class CaseFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method='filter_search', label='بحث')

    class Meta:
        model = Case
        fields = {
            'status': ['exact'],
            'case_type': ['exact'],
            'priority': ['exact'],
            'court_type': ['exact'],
            'client': ['exact'],
            'lead_lawyer': ['exact'],
        }

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(
            Q(title__icontains=value)
            | Q(case_number__icontains=value)
            | Q(court_case_number__icontains=value)
            | Q(opponent_name__icontains=value)
        )


class CaseUpdateFilter(django_filters.FilterSet):
    class Meta:
        model = CaseUpdate
        fields = ['case']
