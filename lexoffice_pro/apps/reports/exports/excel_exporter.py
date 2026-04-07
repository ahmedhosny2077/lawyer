from __future__ import annotations

from io import BytesIO
from typing import Any, Sequence

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


class ReportExcelExporter:
    """تصدير تقرير إلى Excel باستخدام openpyxl."""

    def __init__(self, sheet_title: str = 'تقرير'):
        self.sheet_title = sheet_title[:31]

    def build(self, headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> bytes:
        wb = Workbook()
        ws = wb.active
        ws.title = self.sheet_title
        header_fill = PatternFill('solid', fgColor='1E3A5F')
        header_font = Font(color='FFFFFF', bold=True)
        for col, h in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.fill = header_fill
            cell.font = header_font
        for r_idx, row in enumerate(rows, start=2):
            for c_idx, val in enumerate(row, start=1):
                ws.cell(row=r_idx, column=c_idx, value=val)
        for col in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 18
        buf = BytesIO()
        wb.save(buf)
        return buf.getvalue()

    def from_key_value(self, summary: dict[str, Any]) -> bytes:
        headers = ('البند', 'القيمة')
        rows = [(k, v) for k, v in summary.items()]
        return self.build(headers, rows)
