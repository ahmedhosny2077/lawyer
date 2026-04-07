import json

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db import models
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import DetailView, ListView
from django.views.generic.edit import CreateView, DeleteView, UpdateView
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.accounts.mixins import ModulePermissionMixin

from .filters import ClientFilter
from .forms import ClientForm
from .models import Client, ClientContact
from .serializers import ClientContactSerializer, ClientListSerializer, ClientSerializer


class ClientListView(LoginRequiredMixin, ModulePermissionMixin, ListView):
    module_code = 'clients'
    required_action = 'view'
    model = Client
    template_name = 'clients/list.html'
    context_object_name = 'clients'
    paginate_by = 20

    def get_queryset(self):
        qs = Client.objects.select_related('assigned_lawyer', 'created_by')
        self.filterset = ClientFilter(self.request.GET, queryset=qs)
        return self.filterset.qs.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter'] = self.filterset
        return context


class ClientDetailView(LoginRequiredMixin, ModulePermissionMixin, DetailView):
    module_code = 'clients'
    required_action = 'view'
    model = Client
    template_name = 'clients/detail.html'
    context_object_name = 'client'

    def get_queryset(self):
        return Client.objects.select_related(
            'assigned_lawyer', 'created_by', 'office_lawyer'
        ).prefetch_related('contacts')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        client = self.object
        from django.db.models import Q, Sum
        from apps.invoices.models import Invoice
        from apps.payments.models import Payment

        from django.db.models import Count
        cases_qs = client.cases.select_related('lead_lawyer', 'office_lawyer').annotate(
            session_count=Count('court_sessions')
        ).order_by('-created_at')
        invoices = Invoice.objects.filter(client=client)
        payments = Payment.objects.filter(
            Q(client=client) | Q(invoice__client=client)
        ).distinct()

        total_agreed = cases_qs.aggregate(s=Sum('agreed_fee'))['s'] or 0
        total_paid = payments.aggregate(s=Sum('amount'))['s'] or 0
        total_remaining = float(total_agreed) - float(total_paid)

        ctx['total_invoiced'] = total_agreed
        ctx['total_paid'] = total_paid
        ctx['total_remaining'] = total_remaining if total_remaining > 0 else 0
        ctx['invoices_count'] = invoices.count()
        ctx['payments_count'] = payments.count()
        ctx['cases_list'] = cases_qs
        ctx['invoices_list'] = invoices.order_by('-created_at')
        ctx['payments_list'] = payments.select_related('invoice', 'case').order_by('-payment_date')

        from apps.sessions.models import CourtSession
        sessions_qs = CourtSession.objects.filter(
            case__client=client
        ).select_related(
            'case', 'attending_lawyer', 'office_lawyer'
        ).order_by('-scheduled_date', '-scheduled_time')
        ctx['sessions_list'] = sessions_qs
        ctx['sessions_count'] = sessions_qs.count()

        return ctx


class ClientCreateView(LoginRequiredMixin, ModulePermissionMixin, SuccessMessageMixin, CreateView):
    module_code = 'clients'
    required_action = 'create'
    model = Client
    form_class = ClientForm
    template_name = 'clients/create.html'
    success_message = 'تم تسجيل العميل بنجاح.'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from apps.settings_app.models import Lawyer
        ctx['office_lawyers'] = Lawyer.objects.filter(is_active=True).order_by('name')
        return ctx

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        self._save_contacts(self.object)
        return response

    def _save_contacts(self, client):
        names = self.request.POST.getlist('contact_name')
        phones = self.request.POST.getlist('contact_phone')
        emails = self.request.POST.getlist('contact_email')
        positions = self.request.POST.getlist('contact_position')
        primaries = self.request.POST.getlist('contact_is_primary')
        for i, name in enumerate(names):
            if not name.strip():
                continue
            is_primary = primaries[i] == '1' if i < len(primaries) else False
            ClientContact.objects.create(
                client=client,
                name=name.strip(),
                phone=phones[i].strip() if i < len(phones) else '',
                email=emails[i].strip() if i < len(emails) else '',
                position=positions[i].strip() if i < len(positions) else '',
                is_primary=is_primary,
            )

    def get_success_url(self):
        return reverse_lazy('clients:detail', kwargs={'pk': self.object.pk})


class ClientUpdateView(LoginRequiredMixin, ModulePermissionMixin, SuccessMessageMixin, UpdateView):
    module_code = 'clients'
    required_action = 'edit'
    model = Client
    form_class = ClientForm
    template_name = 'clients/edit.html'
    success_message = 'تم تحديث بيانات العميل بنجاح.'

    def get_queryset(self):
        return Client.objects.select_related('assigned_lawyer', 'created_by').prefetch_related('contacts')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        contacts_data = list(
            self.object.contacts.values('id', 'name', 'phone', 'email', 'position', 'is_primary')
        )
        ctx['existing_contacts'] = json.dumps(contacts_data, ensure_ascii=False)
        return ctx

    def form_valid(self, form):
        response = super().form_valid(form)
        self._save_contacts(self.object)
        return response

    def _save_contacts(self, client):
        keep_ids = set()
        existing_ids = self.request.POST.getlist('contact_id')
        names = self.request.POST.getlist('contact_name')
        phones = self.request.POST.getlist('contact_phone')
        emails = self.request.POST.getlist('contact_email')
        positions = self.request.POST.getlist('contact_position')
        primaries = self.request.POST.getlist('contact_is_primary')
        for i, name in enumerate(names):
            if not name.strip():
                continue
            cid = existing_ids[i] if i < len(existing_ids) else ''
            is_primary = primaries[i] == '1' if i < len(primaries) else False
            data = dict(
                name=name.strip(),
                phone=phones[i].strip() if i < len(phones) else '',
                email=emails[i].strip() if i < len(emails) else '',
                position=positions[i].strip() if i < len(positions) else '',
                is_primary=is_primary,
            )
            if cid:
                ClientContact.objects.filter(pk=cid, client=client).update(**data)
                keep_ids.add(int(cid))
            else:
                obj = ClientContact.objects.create(client=client, **data)
                keep_ids.add(obj.pk)
        client.contacts.exclude(pk__in=keep_ids).delete()

    def get_success_url(self):
        return reverse_lazy('clients:detail', kwargs={'pk': self.object.pk})


class ClientDeleteView(LoginRequiredMixin, ModulePermissionMixin, SuccessMessageMixin, DeleteView):
    module_code = 'clients'
    required_action = 'delete'
    model = Client
    template_name = 'clients/confirm_delete.html'
    success_url = reverse_lazy('clients:list')
    success_message = 'تم حذف العميل بنجاح.'


class ClientStatementView(LoginRequiredMixin, ModulePermissionMixin, DetailView):
    module_code = 'clients'
    required_action = 'view'
    model = Client
    template_name = 'clients/statement.html'
    context_object_name = 'client'

    def get_queryset(self):
        return Client.objects.select_related('assigned_lawyer', 'created_by', 'office_lawyer')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from decimal import Decimal
        from django.db.models import Q, Sum
        from apps.cases.models import Case
        from apps.payments.models import Payment

        client = self.object
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')

        cases_qs = Case.objects.filter(client=client).select_related(
            'lead_lawyer', 'office_lawyer'
        ).order_by('-created_at')

        pay_qs = Payment.objects.filter(
            Q(client=client) | Q(invoice__client=client)
        ).distinct()

        if date_from:
            pay_qs = pay_qs.filter(payment_date__gte=date_from)
        if date_to:
            pay_qs = pay_qs.filter(payment_date__lte=date_to)

        transactions = []

        for case in cases_qs:
            fee = float(case.agreed_fee or 0)
            if fee <= 0:
                continue
            case_date = case.filing_date or case.created_at.date()
            if date_from and str(case_date) < date_from:
                continue
            if date_to and str(case_date) > date_to:
                continue
            transactions.append({
                'date': case_date,
                'type': 'case_fee',
                'description': f'أتعاب قضية: {case.title or case.case_number}',
                'ref': case.case_number,
                'debit': fee,
                'credit': 0,
                'status': case.get_status_display() if hasattr(case, 'get_status_display') else '',
                'case_label': case.title or case.case_number,
            })

        for pay in pay_qs.select_related('invoice', 'case', 'invoice__case').order_by('payment_date', 'created_at'):
            case_label = ''
            if pay.case:
                case_label = pay.case.title or pay.case.case_number or ''
            elif pay.invoice and pay.invoice.case:
                case_label = pay.invoice.case.title or pay.invoice.case.case_number or ''
            ref = pay.reference_number or str(pay.pk)[:8]
            desc = f'دفعة {ref}'
            if case_label:
                desc += f' ({case_label})'
            transactions.append({
                'date': pay.payment_date or pay.created_at.date(),
                'type': 'payment',
                'description': desc,
                'ref': ref,
                'debit': 0,
                'credit': float(pay.amount or 0),
                'status': pay.get_payment_method_display(),
                'case_label': case_label,
            })

        transactions.sort(key=lambda x: x['date'])

        running = Decimal('0')
        for t in transactions:
            running += Decimal(str(t['debit'])) - Decimal(str(t['credit']))
            t['running_balance'] = float(running)

        total_agreed = float(cases_qs.aggregate(s=Sum('agreed_fee'))['s'] or 0)
        total_paid = float(pay_qs.aggregate(s=Sum('amount'))['s'] or 0)
        remaining = total_agreed - total_paid

        ctx['transactions'] = transactions
        ctx['summary'] = {
            'total_invoiced': total_agreed,
            'total_paid': total_paid,
            'remaining': remaining if remaining > 0 else 0,
            'balance': client.balance,
        }

        ctx['cases_list'] = cases_qs
        ctx['cases_count'] = cases_qs.count()

        from apps.settings_app.models import OfficeSettings
        import json as _json
        settings_obj = OfficeSettings.objects.first()
        try:
            ctx['lawyer_names'] = _json.loads(settings_obj.office_lawyer_names or '[]') if settings_obj else []
        except (ValueError, TypeError):
            ctx['lawyer_names'] = []
        return ctx


class SendStatementWhatsAppView(LoginRequiredMixin, ModulePermissionMixin, View):
    module_code = 'clients'
    required_action = 'view'

    def post(self, request, pk):
        import logging
        from datetime import date as date_today
        from decimal import Decimal
        logger = logging.getLogger(__name__)

        try:
            client = Client.objects.filter(pk=pk).first()
            if not client:
                return JsonResponse({'ok': False, 'error': 'العميل غير موجود'})

            phone = getattr(client, 'whatsapp', '') or client.phone
            if not phone:
                return JsonResponse({'ok': False, 'error': 'لا يوجد رقم هاتف أو واتساب للعميل'})

            from apps.cases.models import Case
            from apps.payments.models import Payment
            from django.db.models import Q, Sum

            cases_qs = Case.objects.filter(client=client)
            pay_qs = Payment.objects.filter(
                Q(client=client) | Q(invoice__client=client)
            ).distinct()

            transactions = []
            for case in cases_qs.order_by('created_at'):
                fee = float(case.agreed_fee or 0)
                if fee <= 0:
                    continue
                case_date = case.filing_date or case.created_at.date()
                transactions.append({
                    'date': str(case_date),
                    'type': 'case_fee',
                    'desc': f'أتعاب قضية: {case.title or case.case_number}',
                    'debit': fee,
                    'credit': 0,
                    'case': case.title or case.case_number or '',
                })

            for pay in pay_qs.select_related('invoice', 'case', 'invoice__case').order_by('payment_date', 'created_at'):
                case_label = ''
                if pay.case:
                    case_label = pay.case.title or pay.case.case_number or ''
                elif pay.invoice and pay.invoice.case:
                    case_label = pay.invoice.case.title or pay.invoice.case.case_number or ''
                ref = pay.reference_number or str(pay.pk)[:8]
                desc = f'دفعة {ref}'
                if case_label:
                    desc += f' ({case_label})'
                transactions.append({
                    'date': str(pay.payment_date or pay.created_at.date()),
                    'type': 'payment',
                    'desc': desc,
                    'debit': 0,
                    'credit': float(pay.amount or 0),
                    'case': case_label,
                })

            transactions.sort(key=lambda x: x['date'])

            total_agreed = float(cases_qs.aggregate(s=Sum('agreed_fee'))['s'] or 0)
            total_paid = float(pay_qs.aggregate(s=Sum('amount'))['s'] or 0)
            remaining = total_agreed - total_paid

            from apps.settings_app.models import OfficeSettings
            settings_obj = OfficeSettings.objects.first()
            office_name = settings_obj.office_name if settings_obj else 'LexOffice Pro'
            currency = settings_obj.currency_symbol if settings_obj and settings_obj.currency_symbol else 'ر.س'

            logo_path = None
            if settings_obj and settings_obj.office_logo:
                lp = settings_obj.office_logo.path
                import os as _osp
                if _osp.path.isfile(lp):
                    logo_path = lp

            import json as _json
            try:
                lawyer_names = _json.loads(settings_obj.office_lawyer_names or '[]') if settings_obj else []
            except (ValueError, TypeError):
                lawyer_names = []

            def fmt(val):
                return f'{val:,.2f}'

            # Generate PDF
            from apps.clients.statement_pdf import generate_statement_pdf
            pdf_path = generate_statement_pdf(
                client=client,
                cases_qs=cases_qs,
                payments_qs=pay_qs,
                office_name=office_name,
                currency_symbol=currency,
                logo_path=logo_path,
                lawyer_names=lawyer_names,
            )

            from apps.settings_app.models import MessageTemplate
            status_icon = '✅' if remaining <= 0 else '⚠️'
            caption = MessageTemplate.render(
                'statement_caption',
                client_name=client.full_name, total_agreed=fmt(total_agreed),
                total_paid=fmt(total_paid), remaining=fmt(remaining),
                currency=currency, status_icon=status_icon, office_name=office_name,
            )

            filename = f'كشف_حساب_{client.full_name}_{date_today.today().strftime("%Y%m%d")}.pdf'

            from apps.settings_app.whatsapp_service import send_whatsapp_document
            import threading, os as _os, time as _time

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
            logger.info(f'Statement PDF WhatsApp sent to {phone} for client {client.pk}')
            return JsonResponse({'ok': True})

        except Exception as e:
            logger.error(f'WhatsApp statement send failed: {e}', exc_info=True)
            return JsonResponse({'ok': False, 'error': f'فشل إرسال الرسالة: {str(e)}'})


class DownloadStatementPDFView(LoginRequiredMixin, ModulePermissionMixin, View):
    module_code = 'clients'
    required_action = 'view'

    def get(self, request, pk):
        from django.http import FileResponse
        from apps.cases.models import Case
        from apps.payments.models import Payment
        from django.db.models import Q
        from apps.settings_app.models import OfficeSettings

        client = Client.objects.filter(pk=pk).first()
        if not client:
            return JsonResponse({'error': 'العميل غير موجود'}, status=404)

        settings_obj = OfficeSettings.objects.first()
        office_name = settings_obj.office_name if settings_obj else 'LexOffice Pro'
        currency = settings_obj.currency_symbol if settings_obj and settings_obj.currency_symbol else 'ر.س'

        logo_path = None
        if settings_obj and settings_obj.office_logo:
            lp = settings_obj.office_logo.path
            import os as _osp
            if _osp.path.isfile(lp):
                logo_path = lp

        import json as _json
        try:
            lawyer_names = _json.loads(settings_obj.office_lawyer_names or '[]') if settings_obj else []
        except (ValueError, TypeError):
            lawyer_names = []

        cases_qs = Case.objects.filter(client=client)
        pay_qs = Payment.objects.filter(
            Q(client=client) | Q(invoice__client=client)
        ).distinct()

        from apps.clients.statement_pdf import generate_statement_pdf
        import os
        from datetime import date

        pdf_path = None
        try:
            pdf_path = generate_statement_pdf(
                client=client,
                cases_qs=cases_qs,
                payments_qs=pay_qs,
                office_name=office_name,
                currency_symbol=currency,
                logo_path=logo_path,
                lawyer_names=lawyer_names,
            )

            filename = f'statement_{client.client_number}_{date.today().strftime("%Y%m%d")}.pdf'
            response = FileResponse(open(pdf_path, 'rb'), content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{filename}"'

            import threading
            def _cleanup():
                import time
                time.sleep(5)
                try:
                    os.unlink(pdf_path)
                except OSError:
                    pass
            threading.Thread(target=_cleanup, daemon=True).start()

            return response
        except Exception:
            if pdf_path:
                try:
                    os.unlink(pdf_path)
                except OSError:
                    pass
            raise


class DebtorsListView(LoginRequiredMixin, ModulePermissionMixin, ListView):
    module_code = 'clients'
    required_action = 'view'
    model = Client
    template_name = 'clients/debtors.html'
    context_object_name = 'debtors'
    paginate_by = 50

    def get_queryset(self):
        from decimal import Decimal
        from django.db.models import Sum, Q, Subquery, OuterRef
        from django.db.models.functions import Coalesce
        from apps.payments.models import Payment

        paid_subquery = Payment.objects.filter(
            Q(client=OuterRef('pk')) | Q(invoice__client=OuterRef('pk'))
        ).order_by().values('client').annotate(
            total=Sum('amount')
        ).values('total')[:1]

        qs = Client.objects.annotate(
            debt_total_fees=Coalesce(Sum('cases__agreed_fee'), Decimal('0')),
            debt_total_paid=Coalesce(Subquery(paid_subquery), Decimal('0')),
        ).annotate(
            debt_remaining=models.F('debt_total_fees') - models.F('debt_total_paid'),
        ).filter(
            debt_total_fees__gt=0,
            debt_remaining__gt=0,
        ).order_by('-debt_remaining')

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from django.db.models import Sum
        qs = self.get_queryset()
        agg = qs.aggregate(total=Sum('debt_remaining'))
        ctx['total_debt'] = agg['total'] or 0
        ctx['debtors_count'] = qs.count()
        return ctx


class SendDebtReminderView(LoginRequiredMixin, ModulePermissionMixin, View):
    module_code = 'clients'
    required_action = 'view'

    def post(self, request, pk):
        from apps.settings_app.whatsapp_service import send_whatsapp
        from apps.settings_app.models import OfficeSettings
        from apps.payments.models import Payment
        from django.db.models import Q, Sum
        from decimal import Decimal

        client = Client.objects.filter(pk=pk).first()
        if not client:
            return JsonResponse({'ok': False, 'error': 'العميل غير موجود'})

        phone = getattr(client, 'whatsapp', '') or client.phone
        if not phone:
            return JsonResponse({'ok': False, 'error': 'لا يوجد رقم واتساب أو هاتف للعميل'})

        total_fees = client.cases.aggregate(s=Sum('agreed_fee'))['s'] or Decimal('0')
        total_paid = (
            Payment.objects.filter(
                Q(client=client) | Q(invoice__client=client)
            ).distinct().aggregate(s=Sum('amount'))['s'] or Decimal('0')
        )
        remaining = total_fees - total_paid
        if remaining <= 0:
            return JsonResponse({'ok': False, 'error': 'لا يوجد مبلغ مستحق على العميل'})

        office = OfficeSettings.get_solo()
        office_name = office.office_name or 'LexOffice Pro'
        currency = office.currency_symbol or 'ر.س'

        from apps.settings_app.models import MessageTemplate
        message = MessageTemplate.render(
            'debt_reminder',
            office_name=office_name, client_name=client.full_name,
            amount=f'{remaining:,.3f}', currency=currency,
        )

        ok, data = send_whatsapp(phone, message, background=True)
        if ok:
            return JsonResponse({'ok': True})
        return JsonResponse({'ok': False, 'error': data.get('error', 'فشل إرسال الرسالة')})


class ClientSearchByPhoneView(LoginRequiredMixin, ModulePermissionMixin, View):
    module_code = 'clients'
    required_action = 'view'

    def get(self, request):
        phone = request.GET.get('phone', '').strip()
        if not phone or len(phone) < 3:
            return JsonResponse({'found': False})

        client = Client.objects.filter(
            phone__icontains=phone
        ).first()

        if not client:
            client = Client.objects.filter(
                whatsapp__icontains=phone
            ).first()

        if client:
            return JsonResponse({
                'found': True,
                'id': str(client.pk),
                'name': client.full_name,
                'phone': client.phone,
                'national_id': client.national_id,
            })
        return JsonResponse({'found': False})


class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.select_related('assigned_lawyer', 'created_by').prefetch_related('contacts')
    module_code = 'clients'
    filterset_class = ClientFilter
    search_fields = [
        'client_number',
        'first_name',
        'last_name',
        'company_name',
        'phone',
        'email',
        'national_id',
    ]
    ordering_fields = ['created_at', 'client_number', 'balance', 'last_name', 'company_name']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return ClientListSerializer
        return ClientSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ClientContactViewSet(viewsets.ModelViewSet):
    serializer_class = ClientContactSerializer
    queryset = ClientContact.objects.select_related('client')
    module_code = 'clients'
    filterset_fields = ['client', 'is_primary']
    ordering_fields = ['name', 'is_primary']
    ordering = ['-is_primary', 'name']
