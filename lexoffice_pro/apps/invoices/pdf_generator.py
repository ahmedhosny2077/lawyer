"""توليد PDF للفاتورة باستخدام ReportLab."""
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_invoice_pdf(invoice, buffer=None):
    """
    يبني مستند PDF للفاتورة ويعيد البايتات.
    إن وُجد buffer (مثل BytesIO)، يُكتب فيه ويُعاد نفس الكائن.
    """
    buf = BytesIO() if buffer is None else buffer

    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=f'Invoice {invoice.invoice_number}',
    )
    styles = getSampleStyleSheet()
    story = []

    from apps.settings_app.models import OfficeSettings
    _office_name = OfficeSettings.get_solo().office_name or 'LexOffice Pro'
    story.append(Paragraph(f'<b>{_office_name} — فاتورة / Invoice</b>', styles['Title']))
    story.append(Spacer(1, 0.5 * cm))

    client_label = 'العميل'
    try:
        client = invoice.client
        client_name = getattr(client, 'full_name', None) or str(client)
    except Exception:
        client_name = '—'

    meta_data = [
        ['رقم الفاتورة / Invoice #', invoice.invoice_number],
        ['التاريخ / Date', str(invoice.invoice_date)],
        ['الاستحقاق / Due', str(invoice.due_date)],
        ['الحالة / Status', invoice.get_status_display()],
        [client_label, client_name],
    ]
    meta_table = Table(meta_data, colWidths=[5.5 * cm, 9 * cm])
    meta_table.setStyle(
        TableStyle(
            [
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('BOX', (0, 0), (-1, -1), 0.5, colors.grey),
                ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]
        )
    )
    story.append(meta_table)
    story.append(Spacer(1, 0.6 * cm))

    items_header = ['الوصف / Description', 'الكمية', 'سعر الوحدة', 'الإجمالي']
    items_rows = [items_header]
    for item in invoice.items.all():
        items_rows.append(
            [
                item.description,
                str(item.quantity),
                str(item.unit_price),
                str(item.total),
            ]
        )

    items_table = Table(items_rows, colWidths=[7 * cm, 2 * cm, 3 * cm, 2.5 * cm])
    items_table.setStyle(
        TableStyle(
            [
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e3a5f')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
                ('BOX', (0, 0), (-1, -1), 0.5, colors.grey),
                ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ]
        )
    )
    story.append(items_table)
    story.append(Spacer(1, 0.5 * cm))

    totals_rows = [
        ['المجموع الفرعي / Subtotal', str(invoice.subtotal)],
        ['الخصم % / Discount', str(invoice.discount_percent)],
        ['الضريبة / Tax', str(invoice.tax_amount)],
        ['الإجمالي / Total', str(invoice.total)],
        ['المدفوع / Paid', str(invoice.paid_amount)],
        ['المتبقي / Remaining', str(invoice.remaining_amount)],
    ]
    totals_table = Table(totals_rows, colWidths=[8 * cm, 6.5 * cm])
    totals_table.setStyle(
        TableStyle(
            [
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('LINEABOVE', (0, -2), (-1, -2), 0.5, colors.black),
                ('FONTNAME', (0, -2), (-1, -1), 'Helvetica-Bold'),
            ]
        )
    )
    story.append(totals_table)

    if invoice.notes:
        story.append(Spacer(1, 0.5 * cm))
        story.append(Paragraph(f'<b>ملاحظات / Notes</b><br/>{invoice.notes}', styles['Normal']))

    doc.build(story)
    if isinstance(buf, BytesIO):
        buf.seek(0)
        return buf.getvalue()
    return buf
