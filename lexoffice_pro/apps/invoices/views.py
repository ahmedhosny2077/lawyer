from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q, Sum
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from apps.accounts.mixins import ModulePermissionMixin
from apps.clients.models import Client

from .forms import InvoiceForm
from .models import Invoice


class InvoiceListView(LoginRequiredMixin, ModulePermissionMixin, ListView):
    module_code = 'invoices'
    required_action = 'view'
    model = Invoice
    template_name = 'invoices/list.html'
    context_object_name = 'invoices'
    paginate_by = 20

    def get_queryset(self):
        qs = Invoice.objects.select_related('client', 'case', 'created_by').order_by('-invoice_date', '-created_at')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(invoice_number__icontains=q)
                | Q(client__first_name__icontains=q)
                | Q(client__last_name__icontains=q)
                | Q(client__company_name__icontains=q)
                | Q(notes__icontains=q)
            )
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        client_id = self.request.GET.get('client')
        if client_id:
            qs = qs.filter(client_id=client_id)
        date_from = self.request.GET.get('date_from')
        if date_from:
            qs = qs.filter(invoice_date__gte=date_from)
        date_to = self.request.GET.get('date_to')
        if date_to:
            qs = qs.filter(invoice_date__lte=date_to)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from django.db.models import Count, Q as _Q
        stats = Invoice.objects.aggregate(
            total_count=Count('id'),
            paid_count=Count('id', filter=_Q(status='paid')),
            overdue_count=Count('id', filter=_Q(status='overdue')),
            total_amount=Sum('total'),
        )
        context['summary'] = {
            'total_count': stats['total_count'],
            'paid_count': stats['paid_count'],
            'overdue_count': stats['overdue_count'],
            'total_amount': stats['total_amount'] or 0,
        }
        context['clients'] = Client.objects.only('id', 'first_name', 'last_name', 'company_name', 'client_type').order_by('first_name')[:200]
        return context


class InvoiceDetailView(LoginRequiredMixin, ModulePermissionMixin, DetailView):
    module_code = 'invoices'
    required_action = 'view'
    model = Invoice
    template_name = 'invoices/detail.html'
    context_object_name = 'invoice'

    def get_queryset(self):
        return Invoice.objects.select_related('client', 'client__office_lawyer', 'case', 'created_by').prefetch_related('items')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        import json
        from apps.settings_app.models import OfficeSettings
        settings_obj = OfficeSettings.get_solo()
        try:
            ctx['lawyer_names'] = json.loads(settings_obj.office_lawyer_names or '[]') if settings_obj else []
        except (ValueError, TypeError):
            ctx['lawyer_names'] = []
        return ctx


class InvoiceCreateView(LoginRequiredMixin, ModulePermissionMixin, CreateView):
    module_code = 'invoices'
    required_action = 'create'
    model = Invoice
    form_class = InvoiceForm
    template_name = 'invoices/create.html'
    success_url = reverse_lazy('invoices:list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'تم إنشاء الفاتورة')
        return super().form_valid(form)


class InvoiceUpdateView(LoginRequiredMixin, ModulePermissionMixin, UpdateView):
    module_code = 'invoices'
    required_action = 'edit'
    model = Invoice
    form_class = InvoiceForm
    template_name = 'invoices/edit.html'

    def get_success_url(self):
        return self.object.get_absolute_url()

    def form_valid(self, form):
        messages.success(self.request, 'تم تحديث الفاتورة')
        return super().form_valid(form)


class InvoiceDeleteView(LoginRequiredMixin, ModulePermissionMixin, DeleteView):
    module_code = 'invoices'
    required_action = 'delete'
    model = Invoice
    template_name = 'invoices/confirm_delete.html'
    context_object_name = 'invoice'
    success_url = reverse_lazy('invoices:list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'تم حذف الفاتورة')
        return super().delete(request, *args, **kwargs)
