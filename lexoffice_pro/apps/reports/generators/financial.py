from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from django.db.models import Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone

from apps.expenses.models import Expense
from apps.invoices.models import Invoice
from apps.payments.models import Payment


class FinancialReportGenerator:
    """إيرادات، مصروفات، وأرباح بناءً على الفواتير والمدفوعات والمصروفات."""

    def __init__(self, start: date | None = None, end: date | None = None):
        today = timezone.now().date()
        self.start = start or today.replace(day=1)
        self.end = end or today

    def _decimal(self, v) -> Decimal:
        if v is None:
            return Decimal('0')
        return Decimal(str(v))

    def revenue_from_payments(self) -> Decimal:
        q = Payment.objects.filter(payment_date__gte=self.start, payment_date__lte=self.end)
        return self._decimal(q.aggregate(s=Sum('amount'))['s'])

    def revenue_from_invoices(self) -> Decimal:
        """إجمالي الفواتير (غير الملغاة) في الفترة — أساس الاستحقاق."""
        q = Invoice.objects.filter(
            invoice_date__gte=self.start,
            invoice_date__lte=self.end,
        ).exclude(status='cancelled')
        return self._decimal(q.aggregate(s=Sum('total'))['s'])

    def expenses_total(self) -> Decimal:
        q = Expense.objects.filter(expense_date__gte=self.start, expense_date__lte=self.end)
        return self._decimal(q.aggregate(s=Sum('amount'))['s'])

    def profit(self, use_invoice_accrual: bool = False) -> Decimal:
        rev = self.revenue_from_invoices() if use_invoice_accrual else self.revenue_from_payments()
        return rev - self.expenses_total()

    def summary(self, use_invoice_accrual: bool = False) -> dict[str, Any]:
        pay_rev = self.revenue_from_payments()
        inv_rev = self.revenue_from_invoices()
        exp = self.expenses_total()
        rev = inv_rev if use_invoice_accrual else pay_rev
        return {
            'period': {'start': self.start.isoformat(), 'end': self.end.isoformat()},
            'revenue_payments': float(pay_rev),
            'revenue_invoices': float(inv_rev),
            'expenses': float(exp),
            'profit': float(rev - exp),
            'use_invoice_accrual': use_invoice_accrual,
        }

    def chart_income_vs_expense(self, use_invoice_accrual: bool = False) -> dict[str, Any]:
        """بيانات Chart.js: مقارنة إيرادات شهرية ومصروفات شهرية."""
        pay = (
            Payment.objects.filter(payment_date__gte=self.start, payment_date__lte=self.end)
            .annotate(m=TruncMonth('payment_date'))
            .values('m')
            .annotate(total=Sum('amount'))
            .order_by('m')
        )
        inv = (
            Invoice.objects.filter(
                invoice_date__gte=self.start,
                invoice_date__lte=self.end,
            )
            .exclude(status='cancelled')
            .annotate(m=TruncMonth('invoice_date'))
            .values('m')
            .annotate(total=Sum('total'))
            .order_by('m')
        )
        exp = (
            Expense.objects.filter(expense_date__gte=self.start, expense_date__lte=self.end)
            .annotate(m=TruncMonth('expense_date'))
            .values('m')
            .annotate(total=Sum('amount'))
            .order_by('m')
        )

        months = sorted(
            {r['m'] for r in pay if r['m']} | {r['m'] for r in inv if r['m']} | {r['m'] for r in exp if r['m']}
        )
        labels = [m.strftime('%Y-%m') if m else '' for m in months]

        def month_map(rows, key='m'):
            return {r[key]: float(self._decimal(r['total'])) for r in rows if r.get(key)}

        pay_m = month_map(list(pay))
        inv_m = month_map(list(inv))
        exp_m = month_map(list(exp))

        if use_invoice_accrual:
            income_data = [inv_m.get(m, 0) for m in months]
        else:
            income_data = [pay_m.get(m, 0) for m in months]
        expense_data = [exp_m.get(m, 0) for m in months]

        return {
            'labels': labels,
            'datasets': [
                {'label': 'الإيرادات', 'data': income_data, 'backgroundColor': 'rgba(34, 197, 94, 0.5)'},
                {'label': 'المصروفات', 'data': expense_data, 'backgroundColor': 'rgba(239, 68, 68, 0.5)'},
            ],
        }
