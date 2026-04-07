import json
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Sum, Q, F
from django.db.models.functions import TruncMonth, Coalesce
from django.utils import timezone
from django.views.generic import TemplateView

from apps.cases.models import Case, CaseUpdate
from apps.clients.models import Client
from apps.invoices.models import Invoice
from apps.payments.models import Payment
from apps.sessions.models import CourtSession


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        now = timezone.now()
        today = now.date()
        month_start = today.replace(day=1)
        week_start = today - timedelta(days=today.weekday())

        ctx['total_clients'] = Client.objects.count()
        ctx['total_cases'] = Case.objects.count()
        active_statuses = ('new', 'active', 'on_hold', 'appeal', 'cassation')
        ctx['active_cases'] = Case.objects.filter(status__in=active_statuses).count()
        ctx['today_sessions'] = CourtSession.objects.filter(scheduled_date=today).count()

        pending_inv = Invoice.objects.filter(status__in=('draft', 'sent', 'partial', 'overdue')).exclude(
            status='cancelled'
        )
        ctx['pending_invoices'] = pending_inv.count()

        rev = Payment.objects.filter(payment_date__gte=month_start, payment_date__lte=today).aggregate(
            s=Sum('amount')
        )['s'] or Decimal('0')
        ctx['total_revenue'] = float(rev)

        ctx['new_clients_month'] = Client.objects.filter(created_at__date__gte=month_start).count()

        ctx['week_sessions'] = CourtSession.objects.filter(
            scheduled_date__gte=week_start,
            scheduled_date__lte=week_start + timedelta(days=6),
        ).count()

        won = Case.objects.filter(status='closed_won').count()
        lost = Case.objects.filter(status='closed_lost').count()
        closed_total = won + lost
        ctx['cases_won'] = won
        ctx['cases_lost'] = lost
        ctx['win_rate'] = round((won / closed_total * 100) if closed_total > 0 else 0)

        total_agreed_fees = Case.objects.aggregate(
            s=Sum('agreed_fee'))['s'] or Decimal('0')
        total_collected = Payment.objects.aggregate(
            s=Sum('amount'))['s'] or Decimal('0')
        ctx['collection_rate'] = round(
            (float(total_collected) / float(total_agreed_fees) * 100) if total_agreed_fees > 0 else 0
        )
        ctx['total_invoiced'] = float(total_agreed_fees)
        ctx['total_collected'] = float(total_collected)

        prev_month_start = (month_start - timedelta(days=1)).replace(day=1)
        prev_month_end = month_start - timedelta(days=1)
        prev_rev = Payment.objects.filter(
            payment_date__gte=prev_month_start, payment_date__lte=prev_month_end
        ).aggregate(s=Sum('amount'))['s'] or Decimal('0')
        if prev_rev > 0:
            ctx['revenue_change'] = round(float((rev - prev_rev) / prev_rev * 100))
        else:
            ctx['revenue_change'] = 100 if rev > 0 else 0

        # --- Expenses & Net Profit ---
        from apps.expenses.models import Expense
        month_expenses = Expense.objects.filter(
            expense_date__gte=month_start, expense_date__lte=today
        ).aggregate(s=Sum('amount'))['s'] or Decimal('0')
        ctx['month_expenses'] = float(month_expenses)
        ctx['net_profit'] = float(rev - month_expenses)

        prev_expenses = Expense.objects.filter(
            expense_date__gte=prev_month_start, expense_date__lte=prev_month_end
        ).aggregate(s=Sum('amount'))['s'] or Decimal('0')
        if prev_expenses > 0:
            ctx['expense_change'] = round(float((month_expenses - prev_expenses) / prev_expenses * 100))
        else:
            ctx['expense_change'] = 100 if month_expenses > 0 else 0

        # --- Debtors ---
        from django.db.models import Subquery, OuterRef, DecimalField
        from django.db.models.functions import Coalesce as CoalesceFunc
        total_fees_sub = Case.objects.filter(client=OuterRef('pk')).values('client').annotate(
            s=Sum('agreed_fee')).values('s')
        total_paid_sub = Payment.objects.filter(
            Q(client=OuterRef('pk')) | Q(invoice__client=OuterRef('pk'))
        ).values('client').annotate(s=Sum('amount')).values('s')[:1]

        debtors = Client.objects.annotate(
            total_fees=Coalesce(Subquery(total_fees_sub), Decimal('0'), output_field=DecimalField()),
            total_paid=Coalesce(Subquery(total_paid_sub), Decimal('0'), output_field=DecimalField()),
        ).filter(total_fees__gt=F('total_paid'))
        ctx['debtors_count'] = debtors.count()
        ctx['debtors_total'] = float(debtors.aggregate(
            s=Sum(F('total_fees') - F('total_paid'))
        )['s'] or 0)

        # --- Expiring Documents (next 30 days) ---
        from apps.documents.models import Document
        expiry_threshold = today + timedelta(days=30)
        ctx['expiring_documents'] = (
            Document.objects.filter(
                expiry_date__isnull=False,
                expiry_date__gte=today,
                expiry_date__lte=expiry_threshold,
            ).select_related('case', 'client').order_by('expiry_date')[:10]
        )
        ctx['expiring_docs_count'] = Document.objects.filter(
            expiry_date__isnull=False,
            expiry_date__gte=today,
            expiry_date__lte=expiry_threshold,
        ).count()

        # --- Calendar Events (upcoming) ---
        from apps.calendar_app.models import CalendarEvent
        ctx['upcoming_events'] = (
            CalendarEvent.objects.filter(
                start_datetime__gte=now,
            ).order_by('start_datetime')[:8]
        )

        ctx['today_sessions_list'] = (
            CourtSession.objects.filter(scheduled_date=today)
            .select_related('case', 'case__client')
            .order_by('scheduled_time')
        )

        ctx['recent_activities'] = self._recent_activities()
        ctx['upcoming_sessions'] = (
            CourtSession.objects.filter(scheduled_date__gte=today)
            .select_related('case')
            .order_by('scheduled_date', 'scheduled_time')[:10]
        )
        ctx['overdue_invoices'] = Invoice.objects.filter(
            due_date__lt=today,
        ).exclude(status__in=('paid', 'cancelled', 'refunded')).select_related('client', 'case')[:15]

        status_counts = dict(
            Case.objects.values_list('status').annotate(n=Count('id')).values_list('status', 'n')
        )
        ctx['status_counts'] = status_counts

        ctx['case_distribution_chart_data'] = self._case_distribution_chart()
        ctx['revenue_chart_data'] = self._revenue_chart()
        ctx['case_distribution_chart_json'] = json.dumps(ctx['case_distribution_chart_data'], ensure_ascii=False)
        ctx['revenue_chart_json'] = json.dumps(ctx['revenue_chart_data'], ensure_ascii=False)
        ctx['page_title'] = 'لوحة التحكم'
        return ctx

    def _recent_activities(self):
        items = []
        for c in Case.objects.select_related('client').order_by('-created_at')[:6]:
            items.append(
                {
                    'at': c.created_at,
                    'label': 'قضية',
                    'text': f"{c.case_number} — {c.title[:60]}",
                }
            )
        for inv in Invoice.objects.select_related('client').order_by('-created_at')[:6]:
            items.append(
                {
                    'at': inv.created_at,
                    'label': 'فاتورة',
                    'text': f"{inv.invoice_number} — {inv.client}",
                }
            )
        for u in CaseUpdate.objects.select_related('case').order_by('-update_date')[:6]:
            items.append(
                {
                    'at': u.update_date,
                    'label': 'تحديث قضية',
                    'text': f"{u.case.case_number}: {u.update_text[:80]}",
                }
            )
        items.sort(key=lambda x: x['at'], reverse=True)
        return items[:12]

    def _case_distribution_chart(self):
        rows = Case.objects.values('case_type').annotate(n=Count('id')).order_by('-n')
        labels = [dict(Case.CASE_TYPE_CHOICES).get(r['case_type'], r['case_type']) for r in rows]
        data = [r['n'] for r in rows]
        return {
            'labels': labels,
            'datasets': [{'label': 'توزيع القضايا', 'data': data, 'backgroundColor': 'rgba(59, 130, 246, 0.55)'}],
        }

    def _revenue_chart(self):
        end = timezone.now().date()
        start = end - timedelta(days=365)
        rows = (
            Payment.objects.filter(payment_date__gte=start, payment_date__lte=end)
            .annotate(m=TruncMonth('payment_date'))
            .values('m')
            .annotate(total=Sum('amount'))
            .order_by('m')
        )
        labels = [r['m'].strftime('%Y-%m') if r['m'] else '' for r in rows]
        data = [float(r['total'] or 0) for r in rows]
        return {
            'labels': labels,
            'datasets': [{'label': 'الإيرادات الشهرية', 'data': data, 'borderColor': 'rgb(34, 197, 94)', 'fill': False}],
        }
