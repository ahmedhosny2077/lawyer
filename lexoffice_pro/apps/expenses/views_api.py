from rest_framework import viewsets

from .models import Expense, ExpenseCategory
from .serializers import ExpenseCategorySerializer, ExpenseListSerializer, ExpenseSerializer


class ExpenseCategoryViewSet(viewsets.ModelViewSet):
    module_code = 'expenses'
    queryset = ExpenseCategory.objects.all()
    serializer_class = ExpenseCategorySerializer
    filterset_fields = ['is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name']


class ExpenseViewSet(viewsets.ModelViewSet):
    module_code = 'expenses'
    queryset = Expense.objects.select_related('category', 'case', 'approved_by', 'created_by').prefetch_related(
        'receipt_files'
    )
    filterset_fields = ['category', 'case', 'expense_date']
    search_fields = ['title', 'description']
    ordering_fields = ['expense_date', 'created_at', 'amount']

    def get_serializer_class(self):
        if self.action == 'list':
            return ExpenseListSerializer
        return ExpenseSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
