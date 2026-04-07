from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from django.db.models import Count
from django.db.models.functions import TruncDate, TruncWeek, TruncMonth
from django.utils import timezone

from apps.sessions.models import CourtSession


class SessionsReportGenerator:
    """إحصائيات الجلسات يومياً / أسبوعياً / شهرياً."""

    def __init__(self, start: date | None = None, end: date | None = None):
        today = timezone.now().date()
        self.end = end or today
        self.start = start or (self.end - timedelta(days=90))

    def base_qs(self):
        return CourtSession.objects.filter(
            scheduled_date__gte=self.start,
            scheduled_date__lte=self.end,
        )

    def daily(self) -> list[dict[str, Any]]:
        rows = (
            self.base_qs()
            .annotate(d=TruncDate('scheduled_date'))
            .values('d')
            .annotate(n=Count('id'))
            .order_by('d')
        )
        return [{'period': r['d'].isoformat() if r['d'] else '', 'count': r['n']} for r in rows]

    def weekly(self) -> list[dict[str, Any]]:
        rows = (
            self.base_qs()
            .annotate(w=TruncWeek('scheduled_date'))
            .values('w')
            .annotate(n=Count('id'))
            .order_by('w')
        )
        return [{'period': r['w'].isoformat() if r['w'] else '', 'count': r['n']} for r in rows]

    def monthly(self) -> list[dict[str, Any]]:
        rows = (
            self.base_qs()
            .annotate(m=TruncMonth('scheduled_date'))
            .values('m')
            .annotate(n=Count('id'))
            .order_by('m')
        )
        return [{'period': r['m'].strftime('%Y-%m') if r['m'] else '', 'count': r['n']} for r in rows]

    def summary(self) -> dict[str, Any]:
        qs = self.base_qs()
        return {
            'total_sessions': qs.count(),
            'by_result': list(qs.values('result').annotate(n=Count('id')).order_by('-n')),
            'daily': self.daily(),
            'weekly': self.weekly(),
            'monthly': self.monthly(),
        }

    def chart_line(self, granularity: str = 'monthly') -> dict[str, Any]:
        if granularity == 'daily':
            series = self.daily()
        elif granularity == 'weekly':
            series = self.weekly()
        else:
            series = self.monthly()
        labels = [x['period'] for x in series]
        data = [x['count'] for x in series]
        return {
            'labels': labels,
            'datasets': [{'label': 'عدد الجلسات', 'data': data, 'borderColor': 'rgb(99, 102, 241)', 'fill': False}],
        }
