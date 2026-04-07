from rest_framework import serializers

from .models import Expense, ExpenseCategory, ExpenseReceipt


class ExpenseCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseCategory
        fields = ('id', 'name', 'description', 'is_active')


class ExpenseReceiptSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseReceipt
        fields = ('id', 'expense', 'file', 'uploaded_at')
        read_only_fields = ('id', 'uploaded_at')

    def validate_file(self, value):
        import os
        ALLOWED_EXT = {'.pdf', '.jpg', '.jpeg', '.png', '.gif', '.webp', '.doc', '.docx', '.xls', '.xlsx'}
        MAX_SIZE = 10 * 1024 * 1024
        if value:
            ext = os.path.splitext(value.name)[1].lower()
            if ext not in ALLOWED_EXT:
                raise serializers.ValidationError(f'نوع الملف غير مسموح ({ext})')
            if value.size > MAX_SIZE:
                raise serializers.ValidationError('حجم الملف يتجاوز الحد المسموح (10 ميجابايت)')
        return value


class ExpenseSerializer(serializers.ModelSerializer):
    receipt_files = ExpenseReceiptSerializer(many=True, read_only=True)

    class Meta:
        model = Expense
        fields = (
            'id',
            'category',
            'title',
            'amount',
            'expense_date',
            'description',
            'case',
            'approved_by',
            'created_by',
            'created_at',
            'receipt_files',
        )
        read_only_fields = ('id', 'approved_by', 'created_by', 'created_at')


class ExpenseListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = (
            'id',
            'category',
            'title',
            'amount',
            'expense_date',
            'case',
            'created_at',
        )
