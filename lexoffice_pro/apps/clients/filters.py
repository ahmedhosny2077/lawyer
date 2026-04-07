import django_filters
from django.db.models import Q

from .models import Client


class ClientFilter(django_filters.FilterSet):
    q = django_filters.CharFilter(method='filter_search', label='بحث')
    client_type = django_filters.ChoiceFilter(choices=Client.CLIENT_TYPE_CHOICES)
    status = django_filters.ChoiceFilter(choices=Client.STATUS_CHOICES)
    assigned_lawyer = django_filters.UUIDFilter(field_name='assigned_lawyer')
    country = django_filters.CharFilter(lookup_expr='icontains')
    created_at__gte = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_at__lte = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = Client
        fields = [
            'q',
            'client_type',
            'status',
            'assigned_lawyer',
            'country',
            'created_at__gte',
            'created_at__lte',
        ]

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(
            Q(client_number__icontains=value)
            | Q(first_name__icontains=value)
            | Q(last_name__icontains=value)
            | Q(company_name__icontains=value)
            | Q(phone__icontains=value)
            | Q(whatsapp__icontains=value)
            | Q(email__icontains=value)
            | Q(national_id__icontains=value)
            | Q(cases__court_auto_number__icontains=value)
            | Q(cases__court_case_number__icontains=value)
            | Q(cases__opponent_name__icontains=value)
        ).distinct()
