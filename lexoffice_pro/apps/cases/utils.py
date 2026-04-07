import re

from django.db import transaction
from django.utils import timezone


def generate_case_number():
    """
    يولّد رقم قضية داخلي بالشكل CASE-{year}-{sequence:04d}
    مع قفل للحماية من التكرار عند الإنشاء المتزامن.
    """
    from .models import Case

    year = timezone.localdate().year
    prefix = f'CASE-{year}-'
    pattern = re.compile(rf'^{re.escape(prefix)}(\d+)$')

    with transaction.atomic():
        existing = (
            Case.objects
            .select_for_update()
            .filter(case_number__startswith=prefix)
            .values_list('case_number', flat=True)
        )
        max_seq = 0
        for case_number in existing:
            match = pattern.match(case_number)
            if match:
                max_seq = max(max_seq, int(match.group(1)))
        return f'{prefix}{max_seq + 1:04d}'
