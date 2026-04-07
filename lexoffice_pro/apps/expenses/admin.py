from django.contrib import admin

from .models import Expense, ExpenseCategory, ExpenseReceipt


class ExpenseReceiptInline(admin.TabularInline):
    model = ExpenseReceipt
    extra = 0


@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'amount', 'expense_date', 'case', 'created_by', 'created_at')
    list_filter = ('category', 'expense_date')
    search_fields = ('title', 'description')
    raw_id_fields = ('case', 'approved_by', 'created_by')
    inlines = [ExpenseReceiptInline]
    date_hierarchy = 'expense_date'


@admin.register(ExpenseReceipt)
class ExpenseReceiptAdmin(admin.ModelAdmin):
    list_display = ('expense', 'file', 'uploaded_at')
    raw_id_fields = ('expense',)
