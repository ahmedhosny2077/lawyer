"""
Helpers for holidays and calendar ranges.
"""
from __future__ import annotations

import datetime as dt
from typing import List, Tuple

from django.utils import timezone


def _ensure_date(d: dt.date | dt.datetime) -> dt.date:
    if isinstance(d, dt.datetime):
        if timezone.is_aware(d):
            return timezone.localdate(d)
        return d.date()
    return d


def holiday_occurrences_in_range(
    holiday_name: str,
    month: int,
    day: int,
    range_start: dt.date,
    range_end: dt.date,
) -> List[Tuple[dt.date, str]]:
    """
    Expand a recurring yearly holiday (month/day) into concrete dates within [range_start, range_end].
    Returns list of (date, name) tuples.
    """
    out: List[Tuple[dt.date, str]] = []
    y0, y1 = range_start.year, range_end.year
    for year in range(y0, y1 + 1):
        try:
            occ = dt.date(year, month, day)
        except ValueError:
            continue
        if range_start <= occ <= range_end:
            out.append((occ, holiday_name))
    return out


def calculate_holidays_for_range(
    range_start: dt.date | dt.datetime,
    range_end: dt.date | dt.datetime,
    holiday_queryset=None,
) -> List[dict]:
    """
    Build a list of holiday dicts suitable for merging with calendar JSON.
    If holiday_queryset is provided (Holiday model queryset), includes DB holidays
    and expands is_recurring_yearly across the range.
    """
    rs = _ensure_date(range_start)
    re_ = _ensure_date(range_end)
    items: List[dict] = []

    if holiday_queryset is not None:
        for h in holiday_queryset:
            if h.is_recurring_yearly:
                occs = holiday_occurrences_in_range(
                    h.name, h.date.month, h.date.day, rs, re_
                )
                for d, name in occs:
                    items.append(
                        {
                            'date': d,
                            'name': name,
                            'source': 'holiday',
                            'recurring_yearly': True,
                        }
                    )
            else:
                if rs <= h.date <= re_:
                    items.append(
                        {
                            'date': h.date,
                            'name': h.name,
                            'source': 'holiday',
                            'recurring_yearly': False,
                        }
                    )

    return sorted(items, key=lambda x: x['date'])


def events_overlapping_range(queryset, range_start, range_end):
    """Filter events that overlap [range_start, range_end) in UTC-aware sense."""
    from django.db.models import Q

    if isinstance(range_start, str):
        range_start = dt.datetime.fromisoformat(range_start.replace('Z', '+00:00'))
    if isinstance(range_end, str):
        range_end = dt.datetime.fromisoformat(range_end.replace('Z', '+00:00'))

    if timezone.is_naive(range_start):
        range_start = timezone.make_aware(range_start, timezone.get_current_timezone())
    if timezone.is_naive(range_end):
        range_end = timezone.make_aware(range_end, timezone.get_current_timezone())

    return queryset.filter(
        Q(
            end_datetime__isnull=False,
            start_datetime__lt=range_end,
            end_datetime__gt=range_start,
        )
        | Q(
            end_datetime__isnull=True,
            start_datetime__gte=range_start,
            start_datetime__lt=range_end,
        )
    )


def default_event_colors(event_type: str) -> str:
    palette = {
        'session': '#2563eb',
        'meeting': '#7c3aed',
        'deadline': '#dc2626',
        'reminder': '#ca8a04',
        'personal': '#059669',
        'other': '#64748b',
    }
    return palette.get(event_type, palette['other'])
