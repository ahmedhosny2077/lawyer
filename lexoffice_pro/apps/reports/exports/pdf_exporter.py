from __future__ import annotations

from io import BytesIO
from typing import Any, Sequence

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


class ReportPDFExporter:
    """تصدير تقرير بسيط إلى PDF باستخدام ReportLab."""

    def __init__(self, title: str = 'تقرير'):
        self.title = title

    def build(self, headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> bytes:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=2 * cm, leftMargin=2 * cm)
        styles = getSampleStyleSheet()
        story = []
        story.append(Paragraph(self.title, styles['Title']))
        story.append(Spacer(1, 0.5 * cm))
        data = [list(headers)] + [list(r) for r in rows]
        table = Table(data, repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e3a5f')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
                ]
            )
        )
        story.append(table)
        doc.build(story)
        return buffer.getvalue()

    def from_key_value(self, summary: dict[str, Any]) -> bytes:
        headers = ('البند', 'القيمة')
        rows = [(k, str(v)) for k, v in summary.items()]
        return self.build(headers, rows)
