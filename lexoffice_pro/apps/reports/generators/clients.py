from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from django.db.models import Count, Sum
from django.utils import timezone

from apps.clients.models import Client


class ClientsReportGenerator:
    """نشاط العملاء، الأرصدة، والتوزيع."""

    def __init__(self, start: date | None = None, end: date | None = None):
        self.start = start
        self.end = end

    def base_qs(self):
        qs = Client.objects.all()
        if self.start:
            qs = qs.filter(created_at__date__gte=self.start)
        if self.end:
            qs = qs.filter(created_at__date__lte=self.end)
        return qs

    def by_status(self) -> list[dict[str, Any]]:
        rows = self.base_qs().values('status').annotate(n=Count('id')).order_by('-n')
        return [{'status': r['status'], 'count': r['n']} for r in rows]

    def by_type(self) -> list[dict[str, Any]]:
        rows = self.base_qs().values('client_type').annotate(n=Count('id')).order_by('-n')
        return [{'client_type': r['client_type'], 'count': r['n']} for r in rows]

    def activity_cases_per_client(self, limit: int = 15) -> list[dict[str, Any]]:
        rows = (
            Client.objects.annotate(case_count=Count('cases'))
            .filter(case_count__gt=0)
            .order_by('-case_count')[:limit]
            .values('id', 'client_number', 'first_name', 'last_name', 'company_name', 'case_count')
        )
        out = []
        for r in rows:
            name = r['company_name'] or f"{r['first_name']} {r['last_name']}".strip()
            out.append({'id': str(r['id']), 'name': name, 'cases': r['case_count']})
        return out

    def summary(self) -> dict[str, Any]:
        qs = self.base_qs()
        total_bal = qs.aggregate(s=Sum('balance'))['s'] or Decimal('0')
        return {
            'total_clients': qs.count(),
            'by_status': self.by_status(),
            'by_type': self.by_type(),
            'total_balance': float(total_bal),
            'top_by_cases': self.activity_cases_per_client(),
        }

    def chart_status_doughnut(self) -> dict[str, Any]:
        rows = self.by_status()
        labels = [dict(Client.STATUS_CHOICES).get(r['status'], r['status']) for r in rows]
        data = [r['count'] for r in rows]
        return {
            'labels': labels,
            'datasets': [{'label': 'العملاء', 'data': data, 'backgroundColor': 'rgba(14, 165, 233, 0.6)'}],
        }

    def chart_type_distribution(self) -> dict[str, Any]:
        rows = self.by_type()
        labels = [dict(Client.CLIENT_TYPE_CHOICES).get(r['client_type'], r['client_type']) for r in rows]
        data = [r['count'] for r in rows]
        return {'labels': labels, 'datasets': [{'label': 'نوع العميل', 'data': data}]}
