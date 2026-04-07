from rest_framework import viewsets

from .filters import SessionFilter
from .models import CourtSession
from .serializers import CourtSessionSerializer


class CourtSessionViewSet(viewsets.ModelViewSet):
    module_code = 'sessions'
    queryset = CourtSession.objects.select_related('case', 'attending_lawyer', 'office_lawyer').order_by(
        '-scheduled_date', '-scheduled_time'
    )
    serializer_class = CourtSessionSerializer
    filterset_class = SessionFilter
