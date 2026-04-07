from __future__ import annotations

from datetime import date
from typing import Any

from django.db.models import Count
from django.utils import timezone

from apps.cases.models import Case


class CasesReportGenerator:
    """إحصائيات القضايا النشطة والمغلقة ومعدل الفوز."""

    ACTIVE_STATUSES = ('new', 'active', 'on_hold', 'appeal', 'cassation')
    CLOSED_STATUSES = ('closed_won', 'closed_lost', 'closed_settled')

    def __init__(self, start: date | None = None, end: date | None = None):
        today = timezone.now().date()
        self.start = start
        self.end = end

    def base_qs(self):
        qs = Case.objects.all()
        if self.start:
            qs = qs.filter(created_at__date__gte=self.start)
        if self.end:
            qs = qs.filter(created_at__date__lte=self.end)
        return qs

    def counts(self) -> dict[str, int]:
        from django.db.models import Q
        qs = self.base_qs()
        agg = qs.aggregate(
            total=Count('id'),
            active=Count('id', filter=Q(status__in=self.ACTIVE_STATUSES)),
            closed=Count('id', filter=Q(status__in=self.CLOSED_STATUSES)),
            closed_won=Count('id', filter=Q(status='closed_won')),
            closed_lost=Count('id', filter=Q(status='closed_lost')),
            closed_settled=Count('id', filter=Q(status='closed_settled')),
        )
        return agg

    def win_rate(self, counts: dict | None = None) -> float:
        c = counts or self.counts()
        decided = c['closed_won'] + c['closed_lost']
        if not decided:
            return 0.0
        return round(100.0 * c['closed_won'] / decided, 2)

    def by_type(self) -> list[dict[str, Any]]:
        rows = (
            self.base_qs()
            .values('case_type')
            .annotate(n=Count('id'))
            .order_by('-n')
        )
        return [{'case_type': r['case_type'], 'count': r['n']} for r in rows]

    def summary(self) -> dict[str, Any]:
        c = self.counts()
        return {
            **c,
            'win_rate_percent': self.win_rate(counts=c),
            'by_type': self.by_type(),
        }

    def chart_status_distribution(self) -> dict[str, Any]:
        """Chart.js — توزيع الحالات."""
        rows = self.base_qs().values('status').annotate(n=Count('id')).order_by('-n')
        labels = []
        data = []
        for r in rows:
            code = r['status']
            label = dict(Case.STATUS_CHOICES).get(code, code)
            labels.append(str(label))
            data.append(r['n'])
        return {
            'labels': labels,
            'datasets': [
                {
                    'label': 'عدد القضايا',
                    'data': data,
                    'backgroundColor': [
                        'rgba(59, 130, 246, 0.6)',
                        'rgba(34, 197, 94, 0.6)',
                        'rgba(234, 179, 8, 0.6)',
                        'rgba(239, 68, 68, 0.6)',
                        'rgba(168, 85, 247, 0.6)',
                    ],
                }
            ],
        }

    def chart_case_type_bar(self) -> dict[str, Any]:
        bt = self.by_type()
        labels = [dict(Case.CASE_TYPE_CHOICES).get(x['case_type'], x['case_type']) for x in bt]
        data = [x['count'] for x in bt]
        return {
            'labels': labels,
            'datasets': [{'label': 'القضايا حسب النوع', 'data': data, 'backgroundColor': 'rgba(59, 130, 246, 0.5)'}],
        }
