"""
Generate a styled Arabic PDF for client account statements.
Uses reportlab + arabic-reshaper + python-bidi for RTL text.
"""
import io
import os
import logging
from datetime import date
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Spacer, Paragraph, HRFlowable, Image,
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

import arabic_reshaper
from bidi.algorithm import get_display

logger = logging.getLogger(__name__)

_FONT_REGISTERED = False

FONT_PATHS = [
    'C:/Windows/Fonts/arial.ttf',
    'C:/Windows/Fonts/arialbd.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
]
FONT_BOLD_PATHS = [
    'C:/Windows/Fonts/arialbd.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
]


def _register_fonts():
    global _FONT_REGISTERED
    if _FONT_REGISTERED:
        return

    font_file = None
    for p in FONT_PATHS:
        if os.path.exists(p):
            font_file = p
            break

    bold_file = None
    for p in FONT_BOLD_PATHS:
        if os.path.exists(p):
            bold_file = p
            break

    if font_file:
        pdfmetrics.registerFont(TTFont('ArabicFont', font_file))
    if bold_file:
        pdfmetrics.registerFont(TTFont('ArabicFontBold', bold_file))
    elif font_file:
        pdfmetrics.registerFont(TTFont('ArabicFontBold', font_file))

    _FONT_REGISTERED = True


def _ar(text):
    """Reshape and reorder Arabic text for PDF rendering."""
    if not text:
        return ''
    reshaped = arabic_reshaper.reshape(str(text))
    return get_display(reshaped)


def _fmt(val):
    """Format number with commas."""
    try:
        return f'{float(val):,.2f}'
    except (ValueError, TypeError):
        return '0.00'


# ─── Color Palette ───
C_PRIMARY = colors.HexColor('#1e40af')
C_PRIMARY_LIGHT = colors.HexColor('#dbeafe')
C_DARK = colors.HexColor('#1e293b')
C_GRAY = colors.HexColor('#64748b')
C_LIGHT_BG = colors.HexColor('#f8fafc')
C_WHITE = colors.white
C_GREEN = colors.HexColor('#059669')
C_GREEN_LIGHT = colors.HexColor('#d1fae5')
C_RED = colors.HexColor('#dc2626')
C_RED_LIGHT = colors.HexColor('#fee2e2')
C_AMBER = colors.HexColor('#d97706')
C_AMBER_LIGHT = colors.HexColor('#fef3c7')
C_BORDER = colors.HexColor('#e2e8f0')


def generate_statement_pdf(client, cases_qs, payments_qs, office_name,
                           currency_symbol, logo_path=None,
                           lawyer_names=None):
    """
    Generate a PDF statement and return the file path.
    lawyer_names: list of str — office lawyer names to show under office name.
    Returns: str - path to the temporary PDF file.
    """
    _register_fonts()
    import tempfile
    tmp = tempfile.NamedTemporaryFile(
        suffix='.pdf', prefix='statement_', delete=False
    )
    tmp_path = tmp.name
    tmp.close()

    if lawyer_names is None:
        lawyer_names = []

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        rightMargin=15 * mm, leftMargin=15 * mm,
        topMargin=15 * mm, bottomMargin=15 * mm,
    )

    story = []

    page_w = A4[0]
    content_w = page_w - 30 * mm

    # ─── Styles ───
    s_title = ParagraphStyle(
        'Title', fontName='ArabicFontBold', fontSize=16,
        textColor=C_PRIMARY, alignment=TA_RIGHT, spaceAfter=0,
        leading=20,
    )
    s_subtitle = ParagraphStyle(
        'Subtitle', fontName='ArabicFont', fontSize=10,
        textColor=C_GRAY, alignment=TA_CENTER, spaceAfter=4 * mm,
    )
    s_heading = ParagraphStyle(
        'Heading', fontName='ArabicFontBold', fontSize=12,
        textColor=C_DARK, alignment=TA_RIGHT, spaceAfter=3 * mm,
        spaceBefore=6 * mm,
    )
    s_normal = ParagraphStyle(
        'Normal', fontName='ArabicFont', fontSize=9,
        textColor=C_DARK, alignment=TA_RIGHT,
    )
    s_small = ParagraphStyle(
        'Small', fontName='ArabicFont', fontSize=8,
        textColor=C_GRAY, alignment=TA_CENTER,
    )
    s_office_sub = ParagraphStyle(
        'OfficeSub', fontName='ArabicFont', fontSize=8,
        textColor=C_GRAY, alignment=TA_RIGHT, leading=11,
    )
    s_lawyer_name = ParagraphStyle(
        'LawyerName', fontName='ArabicFontBold', fontSize=8.5,
        textColor=C_DARK, alignment=TA_RIGHT, leading=12,
    )

    # ─── Header: Logo (right for RTL) | Office Name + Lawyers (right) ───
    right_parts = [Paragraph(_ar(office_name), s_title)]
    if lawyer_names:
        right_parts.append(Spacer(1, 1.5 * mm))
        s_for_lawyers = ParagraphStyle(
            'ForLawyers', fontName='ArabicFont', fontSize=7.5,
            textColor=C_GRAY, alignment=TA_RIGHT, leading=10,
        )
        right_parts.append(Paragraph(_ar('للمحاماة والاستشارات القانونية'), s_for_lawyers))
        right_parts.append(Spacer(1, 1 * mm))
        for lname in lawyer_names:
            right_parts.append(Paragraph(_ar(f'المحامي / {lname}'), s_lawyer_name))

    right_col_w = content_w - 35 * mm
    right_table = Table([[item] for item in right_parts], colWidths=[right_col_w])
    right_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))

    has_logo = logo_path and os.path.isfile(logo_path)
    if has_logo:
        try:
            logo_img = Image(logo_path, width=28 * mm, height=28 * mm, kind='proportional')
            logo_col_w = 35 * mm
            logo_table = Table([[logo_img]], colWidths=[logo_col_w])
            logo_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('TOPPADDING', (0, 0), (-1, -1), 0),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
            ]))
            header_data = [[logo_table, right_table]]
            header_table = Table(header_data, colWidths=[logo_col_w, right_col_w])
        except Exception:
            header_data = [[right_table]]
            header_table = Table(header_data, colWidths=[content_w])
    else:
        header_data = [[right_table]]
        header_table = Table(header_data, colWidths=[content_w])

    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 3 * mm))

    story.append(Paragraph(_ar('كشف حساب العميل'), s_subtitle))
    story.append(HRFlowable(
        width='100%', thickness=2, color=C_PRIMARY,
        spaceAfter=4 * mm, spaceBefore=2 * mm,
    ))

    # ─── Client Info ───
    client_name = getattr(client, 'full_name', '') or str(client)
    client_number = getattr(client, 'client_number', '') or ''
    client_phone = getattr(client, 'phone', '') or ''
    lawyer_name = ''
    if hasattr(client, 'office_lawyer') and client.office_lawyer:
        lawyer_name = client.office_lawyer.name or ''
    today_str = date.today().strftime('%Y/%m/%d')

    s_info_bold = ParagraphStyle('', fontName='ArabicFontBold', fontSize=9, textColor=C_DARK, alignment=TA_RIGHT)
    s_info_label = ParagraphStyle('', fontName='ArabicFont', fontSize=9, textColor=C_GRAY, alignment=TA_RIGHT)
    s_info_bold_l = ParagraphStyle('', fontName='ArabicFontBold', fontSize=9, textColor=C_DARK, alignment=TA_LEFT)
    s_info_label_l = ParagraphStyle('', fontName='ArabicFont', fontSize=9, textColor=C_GRAY, alignment=TA_LEFT)

    info_data = [
        [
            Paragraph(_ar(today_str), s_info_bold_l),
            Paragraph(_ar('التاريخ'), s_info_label_l),
            Paragraph(_ar(client_name), s_info_bold),
            Paragraph(_ar('اسم العميل'), s_info_label),
        ],
        [
            Paragraph(_ar(client_phone), s_info_bold_l),
            Paragraph(_ar('الهاتف'), s_info_label_l),
            Paragraph(_ar(client_number), s_info_bold),
            Paragraph(_ar('رقم العميل'), s_info_label),
        ],
    ]
    if lawyer_name:
        info_data.append([
            Paragraph('', s_info_bold_l),
            Paragraph('', s_info_label_l),
            Paragraph(_ar(lawyer_name), s_info_bold),
            Paragraph(_ar('المحامي المسؤول'), s_info_label),
        ])

    info_table = Table(info_data, colWidths=[45 * mm, 30 * mm, 60 * mm, 30 * mm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), C_LIGHT_BG),
        ('ROUNDEDCORNERS', [6, 6, 6, 6]),
        ('BOX', (0, 0), (-1, -1), 1, C_BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, C_BORDER),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 5 * mm))

    # ─── Build Transactions ───
    transactions = []
    for case in cases_qs.order_by('created_at'):
        fee = float(case.agreed_fee or 0)
        if fee <= 0:
            continue
        case_date = case.filing_date or case.created_at.date()
        transactions.append({
            'date': str(case_date),
            'type': 'case_fee',
            'desc': f'أتعاب: {case.title or case.case_number}',
            'debit': fee,
            'credit': 0,
        })

    for pay in payments_qs.select_related('invoice', 'case', 'invoice__case').order_by('payment_date', 'created_at'):
        case_label = ''
        if pay.case:
            case_label = pay.case.title or pay.case.case_number or ''
        elif pay.invoice and getattr(pay.invoice, 'case', None):
            case_label = pay.invoice.case.title or pay.invoice.case.case_number or ''
        ref = getattr(pay, 'reference_number', '') or str(pay.pk)[:8]
        desc = f'دفعة {ref}'
        if case_label:
            desc += f' - {case_label}'
        transactions.append({
            'date': str(pay.payment_date or pay.created_at.date()),
            'type': 'payment',
            'desc': desc,
            'debit': 0,
            'credit': float(pay.amount or 0),
        })

    transactions.sort(key=lambda x: x['date'])

    # ─── Transactions Table ───
    story.append(Paragraph(_ar('تفاصيل الحركات'), s_heading))

    s_cell = ParagraphStyle('Cell', fontName='ArabicFont', fontSize=8.5, textColor=C_DARK, alignment=TA_CENTER)
    s_cell_r = ParagraphStyle('CellR', fontName='ArabicFont', fontSize=8.5, textColor=C_DARK, alignment=TA_RIGHT)
    s_head = ParagraphStyle('Head', fontName='ArabicFontBold', fontSize=8.5, textColor=C_WHITE, alignment=TA_CENTER)

    header_row = [
        Paragraph(_ar('الرصيد'), s_head),
        Paragraph(_ar('دائن (مدفوع)'), s_head),
        Paragraph(_ar('مدين (أتعاب)'), s_head),
        Paragraph(_ar('البيان'), s_head),
        Paragraph(_ar('التاريخ'), s_head),
        Paragraph(_ar('#'), s_head),
    ]

    table_data = [header_row]
    running = Decimal('0')

    for idx, t in enumerate(transactions, 1):
        running += Decimal(str(t['debit'])) - Decimal(str(t['credit']))

        debit_text = _fmt(t['debit']) if t['debit'] > 0 else '-'
        credit_text = _fmt(t['credit']) if t['credit'] > 0 else '-'
        balance_text = _fmt(float(running))

        debit_style = ParagraphStyle('', fontName='ArabicFontBold', fontSize=8.5, textColor=C_RED if t['debit'] > 0 else C_GRAY, alignment=TA_CENTER)
        credit_style = ParagraphStyle('', fontName='ArabicFontBold', fontSize=8.5, textColor=C_GREEN if t['credit'] > 0 else C_GRAY, alignment=TA_CENTER)
        balance_color = C_RED if running > 0 else C_GREEN if running < 0 else C_DARK
        balance_style = ParagraphStyle('', fontName='ArabicFontBold', fontSize=8.5, textColor=balance_color, alignment=TA_CENTER)

        row = [
            Paragraph(_ar(balance_text), balance_style),
            Paragraph(_ar(credit_text), credit_style),
            Paragraph(_ar(debit_text), debit_style),
            Paragraph(_ar(t['desc']), s_cell_r),
            Paragraph(_ar(t['date']), s_cell),
            Paragraph(_ar(str(idx)), s_cell),
        ]
        table_data.append(row)

    if not transactions:
        table_data.append([
            Paragraph(_ar('لا توجد حركات مسجلة'), ParagraphStyle('', fontName='ArabicFont', fontSize=9, textColor=C_GRAY, alignment=TA_CENTER)),
            '', '', '', '', '',
        ])

    col_widths = [30 * mm, 28 * mm, 28 * mm, 50 * mm, 25 * mm, 10 * mm]
    trans_table = Table(table_data, colWidths=col_widths, repeatRows=1)

    style_cmds = [
        ('BACKGROUND', (0, 0), (-1, 0), C_PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), C_WHITE),
        ('FONTNAME', (0, 0), (-1, 0), 'ArabicFontBold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8.5),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('BOX', (0, 0), (-1, -1), 1, C_BORDER),
        ('LINEBELOW', (0, 0), (-1, 0), 1.5, C_PRIMARY),
        ('INNERGRID', (0, 1), (-1, -1), 0.5, C_BORDER),
    ]

    for i in range(1, len(table_data)):
        bg = C_WHITE if i % 2 == 1 else C_LIGHT_BG
        style_cmds.append(('BACKGROUND', (0, i), (-1, i), bg))

    if not transactions:
        style_cmds.append(('SPAN', (0, 1), (-1, 1)))

    trans_table.setStyle(TableStyle(style_cmds))
    story.append(trans_table)
    story.append(Spacer(1, 6 * mm))

    # ─── Summary ───
    from django.db.models import Sum
    total_agreed = float(cases_qs.aggregate(s=Sum('agreed_fee'))['s'] or 0)
    total_paid = float(payments_qs.aggregate(s=Sum('amount'))['s'] or 0)
    remaining = total_agreed - total_paid

    story.append(HRFlowable(
        width='100%', thickness=1.5, color=C_PRIMARY,
        spaceAfter=4 * mm, spaceBefore=2 * mm,
    ))
    story.append(Paragraph(_ar('الملخص المالي'), s_heading))

    s_sum_label = ParagraphStyle('SumL', fontName='ArabicFont', fontSize=10, textColor=C_GRAY, alignment=TA_RIGHT)
    s_sum_val = ParagraphStyle('SumV', fontName='ArabicFontBold', fontSize=10, textColor=C_DARK, alignment=TA_CENTER)

    remaining_color = C_RED if remaining > 0 else C_GREEN
    remaining_bg = C_RED_LIGHT if remaining > 0 else C_GREEN_LIGHT

    summary_data = [
        [
            Paragraph(_ar(f'{_fmt(total_agreed)} {currency_symbol}'), ParagraphStyle('', fontName='ArabicFontBold', fontSize=10, textColor=C_PRIMARY, alignment=TA_CENTER)),
            Paragraph(_ar('إجمالي الأتعاب'), s_sum_label),
        ],
        [
            Paragraph(_ar(f'{_fmt(total_paid)} {currency_symbol}'), ParagraphStyle('', fontName='ArabicFontBold', fontSize=10, textColor=C_GREEN, alignment=TA_CENTER)),
            Paragraph(_ar('إجمالي المدفوع'), s_sum_label),
        ],
        [
            Paragraph(_ar(f'{_fmt(remaining)} {currency_symbol}'), ParagraphStyle('', fontName='ArabicFontBold', fontSize=11, textColor=remaining_color, alignment=TA_CENTER)),
            Paragraph(_ar('المبلغ المتبقي'), ParagraphStyle('', fontName='ArabicFontBold', fontSize=10, textColor=remaining_color, alignment=TA_RIGHT)),
        ],
    ]

    summary_table = Table(summary_data, colWidths=[80 * mm, 80 * mm])
    summary_style = [
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('LINEBELOW', (0, 0), (-1, 1), 0.5, C_BORDER),
        ('BACKGROUND', (0, 2), (-1, 2), remaining_bg),
        ('ROUNDEDCORNERS', [0, 0, 6, 6]),
        ('BOX', (0, 0), (-1, -1), 1, C_BORDER),
    ]
    summary_table.setStyle(TableStyle(summary_style))
    story.append(summary_table)
    story.append(Spacer(1, 8 * mm))

    # ─── Footer ───
    story.append(HRFlowable(
        width='100%', thickness=0.5, color=C_BORDER,
        spaceAfter=3 * mm,
    ))
    footer_text = f'تم إنشاء هذا الكشف آلياً بواسطة نظام {office_name} بتاريخ {today_str}'
    story.append(Paragraph(_ar(footer_text), s_small))

    # ─── Build PDF ───
    doc.build(story)

    with open(tmp_path, 'wb') as f:
        f.write(buf.getvalue())

    logger.info('Statement PDF generated: %s', tmp_path)
    return tmp_path
