import logging
from datetime import timedelta
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView

from apps.accounts.mixins import ModulePermissionMixin
from apps.invoices.models import Invoice, InvoiceItem

from .forms import PaymentForm
from .models import Payment

logger = logging.getLogger(__name__)


def _generate_invoice_number():
    """Generate next sequential invoice number like INV-0001 with locking."""
    from django.db import transaction
    with transaction.atomic():
        last = (
            Invoice.objects
            .select_for_update()
            .filter(invoice_number__startswith='INV-')
            .order_by('-invoice_number')
            .values_list('invoice_number', flat=True)
            .first()
        )
        if last:
            try:
                seq = int(last.split('-')[1]) + 1
            except (ValueError, IndexError):
                seq = Invoice.objects.count() + 1
        else:
            seq = Invoice.objects.count() + 1
        return f'INV-{seq:04d}'


class PaymentListView(LoginRequiredMixin, ModulePermissionMixin, ListView):
    module_code = 'payments'
    required_action = 'view'
    model = Payment
    template_name = 'payments/list.html'
    context_object_name = 'payments'
    paginate_by = 20

    def get_queryset(self):
        qs = Payment.objects.select_related(
            'client', 'case', 'invoice', 'received_by'
        ).order_by('-payment_date', '-created_at')

        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(client__first_name__icontains=q)
                | Q(client__last_name__icontains=q)
                | Q(invoice__invoice_number__icontains=q)
                | Q(reference_number__icontains=q)
                | Q(description__icontains=q)
            )
        method = self.request.GET.get('method')
        if method:
            qs = qs.filter(payment_method=method)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from django.db.models import Count, Q as _Q
        stats = Payment.objects.aggregate(
            count=Count('id'),
            total_amount=Sum('amount'),
            cash_amount=Sum('amount', filter=_Q(payment_method='cash')),
            transfer_amount=Sum('amount', filter=_Q(payment_method='bank_transfer')),
        )
        total_payments = stats['total_amount'] or Decimal('0')

        from apps.expenses.models import Expense
        total_expenses = Expense.objects.aggregate(s=Sum('amount'))['s'] or Decimal('0')

        context['summary'] = {
            'count': stats['count'],
            'total_amount': total_payments,
            'cash_amount': stats['cash_amount'] or Decimal('0'),
            'transfer_amount': stats['transfer_amount'] or Decimal('0'),
            'total_expenses': total_expenses,
            'net_balance': total_payments - total_expenses,
        }
        return context


class PaymentDetailView(LoginRequiredMixin, ModulePermissionMixin, DetailView):
    module_code = 'payments'
    required_action = 'view'
    model = Payment
    template_name = 'payments/detail.html'
    context_object_name = 'payment'

    def get_queryset(self):
        return Payment.objects.select_related(
            'client', 'client__office_lawyer', 'case', 'invoice', 'received_by'
        ).prefetch_related('receipt')


class PaymentCreateView(LoginRequiredMixin, ModulePermissionMixin, CreateView):
    module_code = 'payments'
    required_action = 'create'
    model = Payment
    form_class = PaymentForm
    template_name = 'payments/create.html'
    success_url = reverse_lazy('payments:list')

    def get_initial(self):
        initial = super().get_initial()
        client_id = self.request.GET.get('client')
        if client_id:
            initial['client'] = client_id
        return initial

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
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
        from django.db import transaction
        form.instance.received_by = self.request.user

        with transaction.atomic():
            response = super().form_valid(form)
            payment = self.object
            invoice = self._create_invoice_for_payment(payment)
            payment.invoice = invoice
            payment.save(update_fields=['invoice'])
            self._update_invoice_paid(invoice)

        messages.success(self.request, 'تم تسجيل الدفعة وإنشاء الفاتورة تلقائياً')
        self._send_payment_whatsapp(payment)
        return response

    def _create_invoice_for_payment(self, payment):
        today = timezone.now().date()
        description = payment.description or f'دفعة {payment.get_payment_method_display()}'

        invoice = Invoice.objects.create(
            invoice_number=_generate_invoice_number(),
            client=payment.client,
            case=payment.case,
            status='paid',
            invoice_date=payment.payment_date,
            due_date=payment.payment_date,
            subtotal=payment.amount,
            total=payment.amount,
            paid_amount=payment.amount,
            notes=f'فاتورة مُنشأة تلقائياً من دفعة بتاريخ {payment.payment_date}',
            created_by=self.request.user,
        )
        InvoiceItem.objects.create(
            invoice=invoice,
            description=description,
            quantity=Decimal('1'),
            unit_price=payment.amount,
            total=payment.amount,
        )
        return invoice

    def _update_invoice_paid(self, invoice):
        total_paid = invoice.payments.aggregate(s=Sum('amount'))['s'] or Decimal('0')
        Invoice.objects.filter(pk=invoice.pk).update(
            paid_amount=total_paid,
            status='paid' if total_paid >= invoice.total else 'partial',
        )

    def _send_payment_whatsapp(self, payment):
        try:
            client = payment.client
            phone = getattr(client, 'whatsapp', '') or client.phone
            if not phone:
                return

            from apps.settings_app.models import OfficeSettings
            import os as _osp
            settings_obj = OfficeSettings.objects.first()
            office_name = settings_obj.office_name if settings_obj else 'LexOffice Pro'
            currency = settings_obj.currency_symbol if settings_obj and settings_obj.currency_symbol else 'ر.س'

            logo_path = None
            if settings_obj and settings_obj.office_logo:
                lp = settings_obj.office_logo.path
                if _osp.path.isfile(lp):
                    logo_path = lp

            client_name = f'{client.first_name} {client.last_name}'.strip()
            invoice_num = payment.invoice.invoice_number if payment.invoice else '—'
            amount = f'{payment.amount:,.3f}'
            method_display = payment.get_payment_method_display()

            from apps.settings_app.models import MessageTemplate
            caption = MessageTemplate.render(
                'payment_confirmation',
                client_name=client_name, invoice_number=invoice_num,
                amount=amount, currency=currency,
                payment_method=method_display, payment_date=str(payment.payment_date),
                office_name=office_name,
            )

            import json as _json
            try:
                lawyer_names = _json.loads(settings_obj.office_lawyer_names or '[]') if settings_obj else []
            except (ValueError, TypeError):
                lawyer_names = []

            from apps.payments.invoice_pdf import generate_invoice_pdf
            pdf_path = generate_invoice_pdf(
                payment=payment,
                invoice=payment.invoice,
                office_name=office_name,
                currency_symbol=currency,
                logo_path=logo_path,
                settings_obj=settings_obj,
                lawyer_names=lawyer_names,
            )

            filename = f'فاتورة_{invoice_num}_{payment.payment_date}.pdf'

            import threading, os as _os, time as _time
            from apps.settings_app.whatsapp_service import send_whatsapp_document

            def _send_and_cleanup():
                try:
                    send_whatsapp_document(
                        phone, pdf_path, filename,
                        caption=caption, background=False,
                    )
                finally:
                    _time.sleep(5)
                    try:
                        _os.unlink(pdf_path)
                    except OSError:
                        pass

            threading.Thread(target=_send_and_cleanup, daemon=True).start()
        except Exception:
            logger.exception('Failed to send payment WhatsApp for payment %s', payment.pk)


class ClientCasesAPIView(LoginRequiredMixin, ModulePermissionMixin, ListView):
    """Return cases for a given client as JSON (used by the payment form)."""
    module_code = 'payments'
    required_action = 'create'

    def get(self, request, *args, **kwargs):
        client_id = request.GET.get('client_id', '').strip()
        if not client_id:
            return JsonResponse({'cases': []})
        from apps.cases.models import Case
        cases = Case.objects.filter(client_id=client_id).annotate(
            total_paid=Sum('payments__amount'),
        ).values('id', 'title', 'case_number', 'agreed_fee', 'case_value', 'total_paid')
        result = []
        for c in cases:
            agreed = float(c['agreed_fee'] or 0)
            paid = float(c['total_paid'] or 0)
            result.append({
                'id': str(c['id']),
                'title': c['title'],
                'case_number': c['case_number'],
                'agreed_fee': agreed,
                'total_paid': paid,
                'remaining': max(agreed - paid, 0),
            })
        return JsonResponse({'cases': result})


class PaymentDeleteView(LoginRequiredMixin, ModulePermissionMixin, DeleteView):
    module_code = 'payments'
    required_action = 'delete'
    model = Payment
    template_name = 'payments/confirm_delete.html'
    context_object_name = 'payment'
    success_url = reverse_lazy('payments:list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'تم حذف الدفعة')
        return super().delete(request, *args, **kwargs)
