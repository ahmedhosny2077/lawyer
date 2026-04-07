import logging

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from apps.accounts.mixins import ModulePermissionMixin

from .filters import CaseFilter
from .forms import CaseForm, CaseUpdateForm
from .models import Case

logger = logging.getLogger(__name__)


class CaseListView(LoginRequiredMixin, ModulePermissionMixin, ListView):
    module_code = 'cases'
    required_action = 'view'
    model = Case
    template_name = 'cases/list.html'
    context_object_name = 'cases'
    paginate_by = 20

    def get_queryset(self):
        qs = (
            Case.objects.select_related('client', 'lead_lawyer', 'created_by')
            .prefetch_related('team_members')
            .order_by('-created_at')
        )
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(title__icontains=q)
                | Q(case_number__icontains=q)
                | Q(court_auto_number__icontains=q)
                | Q(court_case_number__icontains=q)
                | Q(opponent_name__icontains=q)
                | Q(opponent_lawyer__icontains=q)
                | Q(client__first_name__icontains=q)
                | Q(client__last_name__icontains=q)
                | Q(client__company_name__icontains=q)
                | Q(client__phone__icontains=q)
                | Q(client__whatsapp__icontains=q)
            )
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        case_type = self.request.GET.get('case_type')
        if case_type:
            qs = qs.filter(case_type=case_type)
        priority = self.request.GET.get('priority')
        if priority:
            qs = qs.filter(priority=priority)
        self.filterset = CaseFilter(self.request.GET, queryset=qs)
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter'] = self.filterset
        context['today'] = timezone.now().date()
        return context


class CaseDetailView(LoginRequiredMixin, ModulePermissionMixin, DetailView):
    module_code = 'cases'
    required_action = 'view'
    model = Case
    template_name = 'cases/detail.html'
    context_object_name = 'case'

    def get_queryset(self):
        return Case.objects.select_related('client', 'lead_lawyer', 'created_by').prefetch_related(
            'team_members'
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        case = self.object

        updates = list(case.updates.select_related('created_by'))
        sessions = list(
            case.court_sessions.select_related('attending_lawyer').order_by(
                'scheduled_date', 'scheduled_time'
            )
        )
        context['updates'] = updates
        context['sessions'] = sessions
        context['updates_count'] = len(updates)
        context['sessions_count'] = len(sessions)

        from django.db.models import Sum, Q, Count
        from apps.payments.models import Payment

        related_counts = Case.objects.filter(pk=case.pk).aggregate(
            docs_count=Count('documents', distinct=True),
            invoices_count=Count('invoices', distinct=True),
            expenses_count=Count('expenses', distinct=True),
        )
        context['documents_count'] = related_counts['docs_count']
        context['invoices_count'] = related_counts['invoices_count']
        context['expenses_count'] = related_counts['expenses_count']

        context['update_form'] = kwargs.get('update_form', CaseUpdateForm())
        context['total_paid'] = Payment.objects.filter(
            Q(case=case) | Q(invoice__case=case)
        ).distinct().aggregate(s=Sum('amount'))['s'] or 0

        from apps.settings_app.models import Lawyer
        context['available_lawyers'] = Lawyer.objects.filter(is_active=True).order_by('name')
        context['is_closed'] = case.status in ('closed_won', 'closed_lost', 'closed_settled')
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = CaseUpdateForm(request.POST)
        if form.is_valid():
            update = form.save(commit=False)
            update.case = self.object
            update.created_by = request.user
            update.save()
            messages.success(request, 'تم إضافة التحديث بنجاح')
            self._send_case_update_whatsapp(self.object, update)
            return redirect('cases:detail', pk=self.object.pk)
        context = self.get_context_data(object=self.object, update_form=form)
        return self.render_to_response(context)

    @staticmethod
    def _send_case_update_whatsapp(case, update):
        try:
            client = case.client
            phone = client.whatsapp or client.phone
            if not phone:
                return
            client_name = f'{client.first_name} {client.last_name}'.strip()
            case_title = case.title or case.case_number
            update_text = update.update_text[:200]
            important_tag = ' ⚠️ مهم' if update.is_important else ''
            from apps.settings_app.models import OfficeSettings, MessageTemplate
            _office_name = OfficeSettings.get_solo().office_name or 'LexOffice Pro'
            msg = MessageTemplate.render(
                'case_update',
                client_name=client_name, case_title=case_title,
                update_text=update_text, important_tag=important_tag,
                office_name=_office_name,
            )
            from apps.settings_app.whatsapp_service import send_whatsapp
            send_whatsapp(phone, msg, background=True)
        except Exception:
            logger.exception('Failed to send case update WhatsApp for case %s', case.pk)


class CaseCreateView(LoginRequiredMixin, ModulePermissionMixin, CreateView):
    module_code = 'cases'
    required_action = 'create'
    model = Case
    form_class = CaseForm
    template_name = 'cases/create.html'

    def get_initial(self):
        initial = super().get_initial()
        client_id = self.request.GET.get('client')
        if client_id:
            initial['client'] = client_id
        return initial

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from apps.settings_app.models import CaseCategory, CourtList, Lawyer
        ctx['office_lawyers'] = Lawyer.objects.filter(is_active=True).order_by('name')
        ctx['case_categories'] = CaseCategory.objects.filter(is_active=True).order_by('name')
        ctx['court_list'] = CourtList.objects.filter(is_active=True).order_by('name')
        client_id = self.request.GET.get('client')
        if client_id:
            from apps.clients.models import Client
            try:
                client = Client.objects.get(pk=client_id)
                ctx['prefilled_client'] = {
                    'id': str(client.pk),
                    'name': client.full_name,
                    'phone': client.phone or '',
                }
            except Client.DoesNotExist:
                pass
        return ctx

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'تم إنشاء القضية بنجاح')
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.get_absolute_url()


class CaseUpdateView(LoginRequiredMixin, ModulePermissionMixin, UpdateView):
    module_code = 'cases'
    required_action = 'edit'
    model = Case
    form_class = CaseForm
    template_name = 'cases/edit.html'

    def form_valid(self, form):
        old_status = Case.objects.filter(pk=self.object.pk).values_list('status', flat=True).first()
        messages.success(self.request, 'تم حفظ التعديلات بنجاح')
        response = super().form_valid(form)
        new_status = self.object.status
        if old_status != new_status:
            self._send_status_change_whatsapp(self.object, old_status, new_status)
        return response

    def get_success_url(self):
        return self.object.get_absolute_url()

    @staticmethod
    def _send_status_change_whatsapp(case, old_status, new_status):
        try:
            client = case.client
            phone = client.whatsapp or client.phone
            if not phone:
                return
            client_name = f'{client.first_name} {client.last_name}'.strip()
            case_title = case.title or case.case_number
            new_display = case.get_status_display()
            from apps.settings_app.models import OfficeSettings, MessageTemplate
            _office_name = OfficeSettings.get_solo().office_name or 'LexOffice Pro'
            msg = MessageTemplate.render(
                'case_status_change',
                client_name=client_name, case_title=case_title,
                new_status=new_display, office_name=_office_name,
            )
            from apps.settings_app.whatsapp_service import send_whatsapp
            send_whatsapp(phone, msg, background=True)
        except Exception:
            logger.exception('Failed to send case status WhatsApp for case %s', case.pk)


class CaseDeleteView(LoginRequiredMixin, ModulePermissionMixin, DeleteView):
    module_code = 'cases'
    required_action = 'delete'
    model = Case
    template_name = 'cases/confirm_delete.html'
    success_url = reverse_lazy('cases:list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'تم حذف القضية')
        return super().delete(request, *args, **kwargs)


class CaseTransferView(LoginRequiredMixin, ModulePermissionMixin, DetailView):
    """نقل القضية من محامي إلى محامي آخر."""
    module_code = 'cases'
    required_action = 'edit'
    model = Case

    def post(self, request, *args, **kwargs):
        case = self.get_object()
        from apps.settings_app.models import Lawyer
        new_lawyer_id = request.POST.get('new_lawyer_id')
        if not new_lawyer_id:
            messages.error(request, 'يرجى اختيار محامي')
            return redirect('cases:detail', pk=case.pk)

        try:
            new_lawyer = Lawyer.objects.get(pk=new_lawyer_id, is_active=True)
        except Lawyer.DoesNotExist:
            messages.error(request, 'المحامي المختار غير موجود أو غير نشط')
            return redirect('cases:detail', pk=case.pk)

        old_lawyer_name = case.office_lawyer.name if case.office_lawyer else '—'
        case.office_lawyer = new_lawyer
        case.save(update_fields=['office_lawyer', 'updated_at'])

        from .models import CaseUpdate
        CaseUpdate.objects.create(
            case=case,
            update_text=f'تم نقل القضية من المحامي {old_lawyer_name} إلى المحامي {new_lawyer.name}',
            created_by=request.user,
            is_important=True,
        )
        messages.success(request, f'تم نقل القضية إلى المحامي {new_lawyer.name} بنجاح')
        return redirect('cases:detail', pk=case.pk)


class CaseCloseView(LoginRequiredMixin, ModulePermissionMixin, DetailView):
    """إغلاق القضية بنتيجة معينة."""
    module_code = 'cases'
    required_action = 'edit'
    model = Case

    def post(self, request, *args, **kwargs):
        case = self.get_object()
        close_status = request.POST.get('close_status')
        outcome_text = request.POST.get('outcome', '').strip()

        valid_close_statuses = ('closed_won', 'closed_lost', 'closed_settled')
        if close_status not in valid_close_statuses:
            messages.error(request, 'حالة إغلاق غير صالحة')
            return redirect('cases:detail', pk=case.pk)

        old_status = case.get_status_display()
        case.status = close_status
        case.closing_date = timezone.now().date()
        if outcome_text:
            case.outcome = outcome_text
        case.save(update_fields=['status', 'closing_date', 'outcome', 'updated_at'])

        status_labels = {
            'closed_won': 'كسب القضية',
            'closed_lost': 'خسارة القضية',
            'closed_settled': 'تسوية',
        }
        label = status_labels.get(close_status, close_status)

        from .models import CaseUpdate
        CaseUpdate.objects.create(
            case=case,
            update_text=f'تم إغلاق القضية — {label}' + (f'\nالنتيجة: {outcome_text}' if outcome_text else ''),
            created_by=request.user,
            is_important=True,
        )

        CaseUpdateView._send_status_change_whatsapp(case, old_status, case.status)
        messages.success(request, f'تم إغلاق القضية — {label}')
        return redirect('cases:detail', pk=case.pk)


class CaseReopenView(LoginRequiredMixin, ModulePermissionMixin, DetailView):
    """إعادة فتح القضية (استئناف / تمييز / إعادة تنشيط)."""
    module_code = 'cases'
    required_action = 'edit'
    model = Case

    def post(self, request, *args, **kwargs):
        case = self.get_object()
        reopen_status = request.POST.get('reopen_status')
        reopen_reason = request.POST.get('reopen_reason', '').strip()

        valid_reopen_statuses = ('appeal', 'cassation', 'active')
        if reopen_status not in valid_reopen_statuses:
            messages.error(request, 'حالة إعادة فتح غير صالحة')
            return redirect('cases:detail', pk=case.pk)

        old_status = case.get_status_display()
        case.status = reopen_status
        case.closing_date = None
        case.save(update_fields=['status', 'closing_date', 'updated_at'])

        status_labels = {
            'appeal': 'استئناف',
            'cassation': 'تمييز / نقض',
            'active': 'إعادة تنشيط',
        }
        label = status_labels.get(reopen_status, reopen_status)

        from .models import CaseUpdate
        CaseUpdate.objects.create(
            case=case,
            update_text=f'تم إعادة فتح القضية — {label}' + (f'\nالسبب: {reopen_reason}' if reopen_reason else ''),
            created_by=request.user,
            is_important=True,
        )

        CaseUpdateView._send_status_change_whatsapp(case, old_status, case.status)
        messages.success(request, f'تم إعادة فتح القضية — {label}')
        return redirect('cases:detail', pk=case.pk)
