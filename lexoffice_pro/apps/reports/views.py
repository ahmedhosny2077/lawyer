from __future__ import annotations

import json
from datetime import datetime
from decimal import Decimal
from typing import Any

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q, Sum
from django.http import HttpResponse
from django.utils import timezone
from django.views import View
from django.views.generic import TemplateView
from rest_framework.response import Response
from rest_framework.views import APIView

from .generators import (
    CasesReportGenerator,
    ClientsReportGenerator,
    FinancialReportGenerator,
    PerformanceReportGenerator,
    SessionsReportGenerator,
)
from apps.accounts.mixins import ModulePermissionMixin

from .serializers import (
    CasesReportSerializer,
    ClientsReportSerializer,
    CustomReportSerializer,
    FinancialReportSerializer,
    PerformanceReportSerializer,
    SessionsReportSerializer,
)


def _parse_date(s: str | None):
    if not s:
        return None
    try:
        return datetime.strptime(s, '%Y-%m-%d').date()
    except ValueError:
        return None


def _get_dates(request):
    """Read date_from/date_to (template) or start/end (API) from GET params."""
    start = _parse_date(request.GET.get('date_from') or request.GET.get('start'))
    end = _parse_date(request.GET.get('date_to') or request.GET.get('end'))
    return start, end


def _chart_json(data: dict[str, Any]) -> str:
    return json.dumps(data, ensure_ascii=False)


# ────────────────────────────────────────────────────
# Reports Index (dashboard)
# ────────────────────────────────────────────────────

class ReportsIndexView(LoginRequiredMixin, ModulePermissionMixin, TemplateView):
    module_code = 'reports'
    required_action = 'view'
    template_name = 'reports/reports_index.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_title'] = 'التقارير والإحصاءات'

        from apps.cases.models import Case
        from apps.clients.models import Client
        from apps.sessions.models import CourtSession
        from apps.invoices.models import Invoice
        from apps.payments.models import Payment
        from apps.expenses.models import Expense

        today = timezone.now().date()
        month_start = today.replace(day=1)

        fin_gen = FinancialReportGenerator()
        fin = fin_gen.summary()
        ctx['total_revenue'] = fin['revenue_payments']
        ctx['total_expenses'] = fin['expenses']
        ctx['total_profit'] = fin['profit']

        case_agg = Case.objects.aggregate(
            total=Count('id'),
            active=Count('id', filter=Q(status__in=('new', 'active', 'on_hold', 'appeal', 'cassation'))),
            new=Count('id', filter=Q(status='new')),
            closed=Count('id', filter=Q(status__in=('closed_won', 'closed_lost', 'closed_settled'))),
        )
        ctx['active_cases'] = case_agg['active']
        ctx['new_cases'] = case_agg['new']
        ctx['closed_cases'] = case_agg['closed']

        session_agg = CourtSession.objects.aggregate(
            total=Count('id'),
            today=Count('id', filter=Q(scheduled_date=today)),
            postponed=Count('id', filter=Q(result='postponed')),
        )
        ctx['total_sessions'] = session_agg['total']
        ctx['today_sessions'] = session_agg['today']
        ctx['postponed_sessions'] = session_agg['postponed']

        ctx['total_clients'] = Client.objects.count()
        ctx['active_clients'] = Client.objects.filter(status='active').count()
        ctx['new_clients_month'] = Client.objects.filter(created_at__date__gte=month_start).count()

        overdue = Invoice.objects.filter(status='sent', due_date__lt=today).aggregate(
            count=Count('id'), total=Sum('total')
        )
        ctx['overdue_invoices'] = overdue['count'] or 0
        ctx['overdue_amount'] = float(overdue['total'] or 0)

        return ctx


# ────────────────────────────────────────────────────
# Financial Report
# ────────────────────────────────────────────────────

class FinancialReportView(LoginRequiredMixin, ModulePermissionMixin, TemplateView):
    module_code = 'reports'
    required_action = 'view'
    template_name = 'reports/financial_report.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        start, end = _get_dates(self.request)
        accrual = self.request.GET.get('accrual') == '1'
        gen = FinancialReportGenerator(start=start, end=end)
        summary = gen.summary(use_invoice_accrual=accrual)

        from apps.invoices.models import Invoice
        today = timezone.now().date()
        overdue_total = Invoice.objects.filter(
            status='sent', due_date__lt=today,
        ).aggregate(s=Sum('total'))['s'] or 0
        summary['overdue'] = float(overdue_total)

        chart_raw = gen.chart_income_vs_expense(use_invoice_accrual=accrual)
        revenue_data = chart_raw['datasets'][0]['data'] if chart_raw['datasets'] else []
        expense_data = chart_raw['datasets'][1]['data'] if len(chart_raw['datasets']) > 1 else []
        profit_data = [r - e for r, e in zip(revenue_data, expense_data)]

        from apps.payments.models import Payment
        method_qs = Payment.objects.filter(
            payment_date__gte=gen.start, payment_date__lte=gen.end
        ).values('payment_method').annotate(total=Sum('amount')).order_by('-total')
        method_labels_map = dict(Payment.PAYMENT_METHOD_CHOICES)
        payment_labels = [method_labels_map.get(r['payment_method'], r['payment_method']) for r in method_qs]
        payment_data = [float(r['total'] or 0) for r in method_qs]

        chart_for_template = {
            'labels': chart_raw['labels'],
            'revenue': revenue_data,
            'expenses': expense_data,
            'profit': profit_data,
            'payment_labels': payment_labels,
            'payment_data': payment_data,
        }

        ctx['report_summary'] = summary
        ctx['chart_data_json'] = _chart_json(chart_for_template)
        ctx['page_title'] = 'التقرير المالي'
        return ctx


# ────────────────────────────────────────────────────
# Cases Report
# ────────────────────────────────────────────────────

class CasesReportView(LoginRequiredMixin, ModulePermissionMixin, TemplateView):
    module_code = 'reports'
    required_action = 'view'
    template_name = 'reports/cases_report.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        start, end = _get_dates(self.request)
        gen = CasesReportGenerator(start=start, end=end)
        s = gen.summary()

        status_chart = gen.chart_status_distribution()
        type_chart = gen.chart_case_type_bar()

        from apps.cases.models import Case
        from django.db.models.functions import TruncMonth
        monthly_qs = gen.base_qs().annotate(m=TruncMonth('created_at')).values('m').annotate(n=Count('id')).order_by('m')
        monthly_labels = [r['m'].strftime('%Y-%m') for r in monthly_qs if r['m']]
        monthly_data = [r['n'] for r in monthly_qs if r['m']]

        ctx['report_data'] = {
            'total': s['total'],
            'active': s['active'],
            'closed': s['closed'],
            'closed_won': s['closed_won'],
            'closed_lost': s['closed_lost'],
            'closed_settled': s['closed_settled'],
            'success_rate': s['win_rate_percent'],
        }
        ctx['chart_data_json'] = _chart_json({
            'status_labels': status_chart['labels'],
            'status_data': status_chart['datasets'][0]['data'] if status_chart['datasets'] else [],
            'type_labels': type_chart['labels'],
            'type_data': type_chart['datasets'][0]['data'] if type_chart['datasets'] else [],
            'monthly_labels': monthly_labels,
            'monthly_data': monthly_data,
        })
        ctx['page_title'] = 'تقرير القضايا'
        return ctx


# ────────────────────────────────────────────────────
# Sessions Report
# ────────────────────────────────────────────────────

class SessionsReportView(LoginRequiredMixin, ModulePermissionMixin, TemplateView):
    module_code = 'reports'
    required_action = 'view'
    template_name = 'reports/sessions_report.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        start, end = _get_dates(self.request)
        g = self.request.GET.get('granularity', 'monthly')
        if g not in ('daily', 'weekly', 'monthly'):
            g = 'monthly'
        gen = SessionsReportGenerator(start=start, end=end)
        s = gen.summary()

        from apps.sessions.models import CourtSession
        qs = gen.base_qs()
        result_agg = dict(qs.values_list('result').annotate(n=Count('id')).values_list('result', 'n'))
        type_agg = dict(qs.values_list('session_type').annotate(n=Count('id')).values_list('session_type', 'n'))

        lawyer_attendance = list(
            qs.filter(office_lawyer__isnull=False)
            .values('office_lawyer__name')
            .annotate(
                total=Count('id'),
                attended=Count('id', filter=Q(result__in=['ruled', 'pleaded', 'settled', 'adjourned'])),
                missed=Count('id', filter=Q(result='absent')),
            )
            .order_by('-total')[:15]
        )
        for la in lawyer_attendance:
            la['name'] = la.pop('office_lawyer__name', '—')
            la['rate'] = round(100 * la['attended'] / la['total'], 1) if la['total'] else 0

        ctx['report_data'] = {
            'total': s['total_sessions'],
            'postponed': result_agg.get('postponed', 0),
            'ruled': result_agg.get('ruled', 0),
            'pleaded': result_agg.get('pleaded', 0),
            'settled': result_agg.get('settled', 0),
            'by_result': [{'result': r['result'], 'count': r['n']} for r in s.get('by_result', [])],
            'lawyer_attendance': lawyer_attendance,
        }

        chart_line = gen.chart_line(granularity=g)
        result_labels = [dict(CourtSession.RESULT_CHOICES).get(k, k) for k in result_agg.keys() if k]
        result_data = [v for k, v in result_agg.items() if k]
        type_labels = [dict(CourtSession.SESSION_TYPE_CHOICES).get(k, k) for k in type_agg.keys() if k]
        type_data = [v for k, v in type_agg.items() if k]

        ctx['chart_data_json'] = _chart_json({
            'monthly_labels': chart_line['labels'],
            'monthly_data': chart_line['datasets'][0]['data'] if chart_line['datasets'] else [],
            'result_labels': result_labels,
            'result_data': result_data,
            'type_labels': type_labels,
            'type_data': type_data,
        })
        ctx['granularity'] = g
        ctx['page_title'] = 'تقرير الجلسات'
        return ctx


# ────────────────────────────────────────────────────
# Clients Report
# ────────────────────────────────────────────────────

class ClientsReportView(LoginRequiredMixin, ModulePermissionMixin, TemplateView):
    module_code = 'reports'
    required_action = 'view'
    template_name = 'reports/clients_report.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        start, end = _get_dates(self.request)
        gen = ClientsReportGenerator(start=start, end=end)
        s = gen.summary()

        status_chart = gen.chart_status_doughnut()
        type_chart = gen.chart_type_distribution()

        from apps.clients.models import Client
        from apps.invoices.models import Invoice
        from django.db.models.functions import TruncMonth
        monthly_qs = gen.base_qs().annotate(m=TruncMonth('created_at')).values('m').annotate(n=Count('id')).order_by('m')
        monthly_labels = [r['m'].strftime('%Y-%m') for r in monthly_qs if r['m']]
        monthly_data = [r['n'] for r in monthly_qs if r['m']]

        top_clients = (
            Client.objects.annotate(
                rev=Sum('invoices__total', filter=Q(invoices__status__in=['sent', 'paid']))
            )
            .filter(rev__gt=0)
            .order_by('-rev')[:10]
        )
        top_labels = [str(c) for c in top_clients]
        top_data = [float(c.rev or 0) for c in top_clients]

        status_map = {r['status']: r['count'] for r in s['by_status']}
        ctx['report_data'] = {
            'total': s['total_clients'],
            'active': status_map.get('active', 0),
            'potential': status_map.get('potential', 0),
            'inactive': status_map.get('inactive', 0),
            'total_balance': s['total_balance'],
            'top_by_cases': s['top_by_cases'],
        }
        ctx['chart_data_json'] = _chart_json({
            'status_labels': status_chart['labels'],
            'status_data': status_chart['datasets'][0]['data'] if status_chart['datasets'] else [],
            'type_labels': type_chart['labels'],
            'type_data': type_chart['datasets'][0]['data'] if type_chart['datasets'] else [],
            'monthly_labels': monthly_labels,
            'monthly_data': monthly_data,
            'top_labels': top_labels,
            'top_data': top_data,
        })
        ctx['page_title'] = 'تقرير العملاء'
        return ctx


# ────────────────────────────────────────────────────
# Custom Report
# ────────────────────────────────────────────────────

class CustomReportView(LoginRequiredMixin, ModulePermissionMixin, TemplateView):
    module_code = 'reports'
    required_action = 'view'
    template_name = 'reports/custom_report.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        start, end = _get_dates(self.request)
        rtype = self.request.GET.get('report_type') or self.request.GET.get('type', '')
        ctx['report_type'] = rtype
        ctx['page_title'] = 'تقرير مخصص'

        if not rtype:
            return ctx

        charts: dict[str, Any] = {}
        summary: dict[str, Any] = {}
        if rtype == 'financial':
            gen = FinancialReportGenerator(start=start, end=end)
            summary = gen.summary()
            charts['main'] = gen.chart_income_vs_expense()
        elif rtype == 'cases':
            gen = CasesReportGenerator(start=start, end=end)
            summary = gen.summary()
            charts['main'] = gen.chart_status_distribution()
        elif rtype == 'clients':
            gen = ClientsReportGenerator(start=start, end=end)
            summary = gen.summary()
            charts['main'] = gen.chart_status_doughnut()
        elif rtype == 'sessions':
            gen = SessionsReportGenerator(start=start, end=end)
            summary = gen.summary()
            charts['main'] = gen.chart_line('monthly')
        elif rtype == 'performance':
            gen = PerformanceReportGenerator(start=start, end=end)
            summary = {'lawyers': gen.summary()}
            charts['main'] = gen.chart_cases_per_lawyer()

        ctx['report_summary'] = summary
        ctx['chart_data_json'] = _chart_json(charts.get('main', {}))
        ctx['has_results'] = bool(rtype)
        return ctx



# ────────────────────────────────────────────────────
# API Views
# ────────────────────────────────────────────────────

class FinancialReportAPIView(APIView):
    module_code = 'reports'

    def get(self, request):
        start = _parse_date(request.query_params.get('start'))
        end = _parse_date(request.query_params.get('end'))
        accrual = request.query_params.get('accrual') == '1'
        gen = FinancialReportGenerator(start=start, end=end)
        s = gen.summary(use_invoice_accrual=accrual)
        chart = gen.chart_income_vs_expense(use_invoice_accrual=accrual)
        data = {
            'period': s.get('period'),
            'revenue_payments': s['revenue_payments'],
            'revenue_invoices': s['revenue_invoices'],
            'expenses': s['expenses'],
            'profit': s['profit'],
            'use_invoice_accrual': s.get('use_invoice_accrual', False),
            'chart': chart,
        }
        ser = FinancialReportSerializer(data=data)
        ser.is_valid(raise_exception=True)
        return Response(ser.validated_data)


class CasesReportAPIView(APIView):
    module_code = 'reports'

    def get(self, request):
        start = _parse_date(request.query_params.get('start'))
        end = _parse_date(request.query_params.get('end'))
        gen = CasesReportGenerator(start=start, end=end)
        c = gen.summary()
        data = {
            'total': c['total'],
            'active': c['active'],
            'closed': c['closed'],
            'win_rate_percent': c['win_rate_percent'],
            'chart_status': gen.chart_status_distribution(),
            'chart_types': gen.chart_case_type_bar(),
        }
        ser = CasesReportSerializer(data=data)
        ser.is_valid(raise_exception=True)
        return Response(ser.validated_data)


class SessionsReportAPIView(APIView):
    module_code = 'reports'

    def get(self, request):
        start = _parse_date(request.query_params.get('start'))
        end = _parse_date(request.query_params.get('end'))
        g = request.query_params.get('granularity', 'monthly')
        if g not in ('daily', 'weekly', 'monthly'):
            g = 'monthly'
        gen = SessionsReportGenerator(start=start, end=end)
        summ = gen.summary()
        data = {
            'total_sessions': summ['total_sessions'],
            'chart': gen.chart_line(granularity=g),
            'granularity': g,
        }
        ser = SessionsReportSerializer(data=data)
        ser.is_valid(raise_exception=True)
        return Response(ser.validated_data)


class ClientsReportAPIView(APIView):
    module_code = 'reports'

    def get(self, request):
        start = _parse_date(request.query_params.get('start'))
        end = _parse_date(request.query_params.get('end'))
        gen = ClientsReportGenerator(start=start, end=end)
        summ = gen.summary()
        data = {
            'total_clients': summ['total_clients'],
            'total_balance': summ['total_balance'],
            'chart_status': gen.chart_status_doughnut(),
            'chart_types': gen.chart_type_distribution(),
        }
        ser = ClientsReportSerializer(data=data)
        ser.is_valid(raise_exception=True)
        return Response(ser.validated_data)


class PerformanceReportAPIView(APIView):
    module_code = 'reports'

    def get(self, request):
        start = _parse_date(request.query_params.get('start'))
        end = _parse_date(request.query_params.get('end'))
        gen = PerformanceReportGenerator(start=start, end=end)
        data = {
            'lawyers': gen.summary(),
            'chart': gen.chart_cases_per_lawyer(),
        }
        ser = PerformanceReportSerializer(data=data)
        ser.is_valid(raise_exception=True)
        return Response(ser.validated_data)


class CustomReportAPIView(APIView):
    module_code = 'reports'

    def get(self, request):
        qp = request.query_params.copy()
        for key in ('start', 'end'):
            if qp.get(key) == '':
                qp.pop(key, None)
        ser_in = CustomReportSerializer(data=qp)
        ser_in.is_valid(raise_exception=True)
        v = ser_in.validated_data
        start = v.get('start')
        end = v.get('end')
        rtype = v['report_type']
        payload: dict[str, Any] = {'report_type': rtype}
        if rtype == 'financial':
            gen = FinancialReportGenerator(start=start, end=end)
            payload['summary'] = gen.summary()
            payload['chart'] = gen.chart_income_vs_expense()
        elif rtype == 'cases':
            gen = CasesReportGenerator(start=start, end=end)
            payload['summary'] = gen.summary()
            payload['chart'] = gen.chart_status_distribution()
        elif rtype == 'clients':
            gen = ClientsReportGenerator(start=start, end=end)
            payload['summary'] = gen.summary()
            payload['chart'] = gen.chart_status_doughnut()
        elif rtype == 'sessions':
            gen = SessionsReportGenerator(start=start, end=end)
            payload['summary'] = gen.summary()
            payload['chart'] = gen.chart_line('monthly')
        else:
            gen = PerformanceReportGenerator(start=start, end=end)
            payload['summary'] = gen.summary()
            payload['chart'] = gen.chart_cases_per_lawyer()
        return Response(payload)


# ────────────────────────────────────────────────────
# PDF / Excel Exports
# ────────────────────────────────────────────────────

class FinancialExportPDFView(LoginRequiredMixin, ModulePermissionMixin, View):
    module_code = 'reports'
    required_action = 'view'

    def get(self, request):
        from .exports import ReportPDFExporter
        start, end = _get_dates(request)
        accrual = request.GET.get('accrual') == '1'
        gen = FinancialReportGenerator(start=start, end=end)
        s = gen.summary(use_invoice_accrual=accrual)
        pdf = ReportPDFExporter(title='التقرير المالي').from_key_value({k: s[k] for k in s if k != 'period'})
        return HttpResponse(pdf, content_type='application/pdf', headers={'Content-Disposition': 'inline; filename="financial.pdf"'})


class FinancialExportExcelView(LoginRequiredMixin, ModulePermissionMixin, View):
    module_code = 'reports'
    required_action = 'view'

    def get(self, request):
        from .exports import ReportExcelExporter
        start, end = _get_dates(request)
        accrual = request.GET.get('accrual') == '1'
        gen = FinancialReportGenerator(start=start, end=end)
        s = gen.summary(use_invoice_accrual=accrual)
        xlsx = ReportExcelExporter('مالي').from_key_value({k: s[k] for k in s if k != 'period'})
        return HttpResponse(
            xlsx,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            headers={'Content-Disposition': 'attachment; filename="financial.xlsx"'},
        )
