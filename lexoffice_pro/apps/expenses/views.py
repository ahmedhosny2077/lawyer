from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from apps.accounts.mixins import ModulePermissionMixin

from .forms import ExpenseForm
from .models import Expense, ExpenseCategory


class ExpenseListView(LoginRequiredMixin, ModulePermissionMixin, ListView):
    module_code = 'expenses'
    required_action = 'view'
    model = Expense
    template_name = 'expenses/list.html'
    context_object_name = 'expenses'
    paginate_by = 20

    def get_queryset(self):
        return Expense.objects.select_related('category', 'case', 'approved_by', 'created_by').order_by(
            '-expense_date', '-created_at'
        )


class ExpenseDetailView(LoginRequiredMixin, ModulePermissionMixin, DetailView):
    module_code = 'expenses'
    required_action = 'view'
    model = Expense
    template_name = 'expenses/detail.html'
    context_object_name = 'expense'

    def get_queryset(self):
        return Expense.objects.select_related('category', 'case', 'approved_by', 'created_by').prefetch_related(
            'receipt_files'
        )


class ExpenseCreateView(LoginRequiredMixin, ModulePermissionMixin, CreateView):
    module_code = 'expenses'
    required_action = 'create'
    model = Expense
    form_class = ExpenseForm
    template_name = 'expenses/create.html'
    success_url = reverse_lazy('expenses:list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'تم تسجيل المصروف')
        return super().form_valid(form)


class ExpenseUpdateView(LoginRequiredMixin, ModulePermissionMixin, UpdateView):
    module_code = 'expenses'
    required_action = 'edit'
    model = Expense
    form_class = ExpenseForm
    template_name = 'expenses/edit.html'
    success_url = reverse_lazy('expenses:list')

    def form_valid(self, form):
        messages.success(self.request, 'تم تحديث المصروف')
        return super().form_valid(form)


class ExpenseDeleteView(LoginRequiredMixin, ModulePermissionMixin, DeleteView):
    module_code = 'expenses'
    required_action = 'delete'
    model = Expense
    template_name = 'expenses/confirm_delete.html'
    context_object_name = 'expense'
    success_url = reverse_lazy('expenses:list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'تم حذف المصروف')
        return super().delete(request, *args, **kwargs)


class ExpenseCategoryManageView(LoginRequiredMixin, ModulePermissionMixin, View):
    module_code = 'expenses'
    required_action = 'view'
    template_name = 'expenses/categories.html'

    def get(self, request):
        from django.db.models import Count, Sum
        categories = (
            ExpenseCategory.objects
            .annotate(
                expense_count=Count('expenses'),
                total_amount=Sum('expenses__amount'),
            )
            .order_by('name')
        )
        total_categories = categories.count()
        active_count = categories.filter(is_active=True).count()
        return render(request, self.template_name, {
            'categories': categories,
            'total_categories': total_categories,
            'active_count': active_count,
            'inactive_count': total_categories - active_count,
        })

    def post(self, request):
        action = request.POST.get('action')
        if action == 'add':
            name = (request.POST.get('name') or '').strip()
            if not name:
                messages.error(request, 'اسم التصنيف مطلوب')
            else:
                ExpenseCategory.objects.create(
                    name=name,
                    description=(request.POST.get('description') or '').strip(),
                )
                messages.success(request, 'تمت إضافة التصنيف')
        elif action == 'edit':
            cat = get_object_or_404(ExpenseCategory, pk=request.POST.get('category_id'))
            name = (request.POST.get('name') or '').strip()
            if not name:
                messages.error(request, 'اسم التصنيف مطلوب')
            else:
                cat.name = name
                cat.description = (request.POST.get('description') or '').strip()
                cat.save(update_fields=['name', 'description'])
                messages.success(request, 'تم تحديث التصنيف')
        elif action == 'toggle':
            cat = get_object_or_404(ExpenseCategory, pk=request.POST.get('category_id'))
            cat.is_active = not cat.is_active
            cat.save(update_fields=['is_active'])
            status = 'تفعيل' if cat.is_active else 'تعطيل'
            messages.success(request, f'تم {status} التصنيف «{cat.name}»')
        elif action == 'delete':
            cat = get_object_or_404(ExpenseCategory, pk=request.POST.get('category_id'))
            try:
                cat.delete()
                messages.success(request, 'تم حذف التصنيف')
            except ProtectedError:
                messages.error(request, 'لا يمكن حذف التصنيف لوجود مصروفات مرتبطة به')
        else:
            messages.error(request, 'إجراء غير صالح')
        return redirect('expenses:categories')
