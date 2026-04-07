from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from django.db.models import Count, Q, Sum

from apps.cases.models import Case
from apps.invoices.models import Invoice


class PerformanceReportGenerator:
    """مؤشرات أداء المحامين (قضايا، نتائج، إيرادات مرتبطة بالفواتير)."""

    def __init__(self, start: date | None = None, end: date | None = None):
        self.start = start
        self.end = end

    def cases_qs(self):
        qs = Case.objects.filter(lead_lawyer__isnull=False)
        if self.start:
            qs = qs.filter(created_at__date__gte=self.start)
        if self.end:
            qs = qs.filter(created_at__date__lte=self.end)
        return qs

    def per_lawyer(self) -> list[dict[str, Any]]:
        rows = (
            self.cases_qs()
            .values('lead_lawyer_id', 'lead_lawyer__first_name', 'lead_lawyer__last_name', 'lead_lawyer__email')
            .annotate(
                cases_total=Count('id'),
                won=Count('id', filter=Q(status='closed_won')),
                lost=Count('id', filter=Q(status='closed_lost')),
            )
            .order_by('-cases_total')
        )
        out = []
        for r in rows:
            name = (
                f"{r.get('lead_lawyer__first_name') or ''} {r.get('lead_lawyer__last_name') or ''}".strip()
                or r.get('lead_lawyer__email')
                or str(r['lead_lawyer_id'])
            )
            out.append(
                {
                    'lawyer_id': r['lead_lawyer_id'],
                    'name': name,
                    'cases_total': r['cases_total'],
                    'closed_won': r['won'],
                    'closed_lost': r['lost'],
                }
            )
        return out

    def revenue_by_lawyer(self) -> dict:
        """مجموع فواتير القضايا لكل محامٍ مسؤول (حسب تاريخ الفاتورة)."""
        inv = Invoice.objects.filter(case__lead_lawyer__isnull=False).exclude(status='cancelled')
        if self.start:
            inv = inv.filter(invoice_date__gte=self.start)
        if self.end:
            inv = inv.filter(invoice_date__lte=self.end)
        rows = (
            inv.values('case__lead_lawyer_id')
            .annotate(total=Sum('total'))
            .order_by('-total')
        )
        return {r['case__lead_lawyer_id']: r['total'] or Decimal('0') for r in rows}

    def summary(self) -> list[dict[str, Any]]:
        rev_map = self.revenue_by_lawyer()
        merged = []
        for row in self.per_lawyer():
            lid = row['lawyer_id']
            t = rev_map.get(lid, Decimal('0'))
            merged.append({**row, 'invoice_total': float(t)})
        return merged

    def chart_cases_per_lawyer(self) -> dict[str, Any]:
        data = self.per_lawyer()[:12]
        labels = [d['name'] for d in data]
        counts = [d['cases_total'] for d in data]
        return {
            'labels': labels,
            'datasets': [{'label': 'قضايا حسب المحامي', 'data': counts, 'backgroundColor': 'rgba(168, 85, 247, 0.55)'}],
        }
