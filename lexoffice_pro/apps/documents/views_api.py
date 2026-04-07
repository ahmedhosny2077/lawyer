from rest_framework import viewsets

from .models import Document
from .serializers import DocumentListSerializer, DocumentSerializer


class DocumentViewSet(viewsets.ModelViewSet):
    module_code = 'documents'
    queryset = Document.objects.select_related('case', 'client', 'uploaded_by')
    filterset_fields = ['document_type', 'case', 'client', 'is_confidential']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'document_date', 'title']

    def get_serializer_class(self):
        if self.action == 'list':
            return DocumentListSerializer
        return DocumentSerializer

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)
