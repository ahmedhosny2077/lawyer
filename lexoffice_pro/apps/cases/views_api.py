from rest_framework import viewsets

from .filters import CaseFilter, CaseUpdateFilter
from .models import Case, CaseUpdate
from .serializers import CaseSerializer, CaseUpdateSerializer


class CaseViewSet(viewsets.ModelViewSet):
    module_code = 'cases'
    queryset = (
        Case.objects.select_related('client', 'lead_lawyer', 'created_by')
        .prefetch_related('team_members', 'updates')
        .order_by('-created_at')
    )
    serializer_class = CaseSerializer
    filterset_class = CaseFilter


class CaseUpdateViewSet(viewsets.ModelViewSet):
    module_code = 'cases'
    queryset = CaseUpdate.objects.select_related('case', 'created_by').order_by('-update_date')
    serializer_class = CaseUpdateSerializer
    filterset_class = CaseUpdateFilter

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
