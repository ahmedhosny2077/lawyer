"""
Generate a premium Arabic invoice PDF for a payment.
Uses reportlab + arabic-reshaper + python-bidi for RTL text.
"""
import io
import os
import logging
import tempfile
from datetime import date
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Spacer, Paragraph, HRFlowable, Image,
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Rect, Line

import arabic_reshaper
from bidi.algorithm import get_display

logger = logging.getLogger(__name__)

_FONT_REGISTERED = False

FONT_PATHS = [
    'C:/Windows/Fonts/arial.ttf',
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
    if not text:
        return ''
    reshaped = arabic_reshaper.reshape(str(text))
    return get_display(reshaped)


def _fmt(val):
    try:
        return f'{float(val):,.3f}'
    except (ValueError, TypeError):
        return '0.000'


# ─── Color Palette ───
C_PRIMARY = colors.HexColor('#1a56db')
C_PRIMARY_DARK = colors.HexColor('#1e3a8a')
C_PRIMARY_LIGHT = colors.HexColor('#dbeafe')
C_PRIMARY_XLIGHT = colors.HexColor('#eff6ff')
C_DARK = colors.HexColor('#111827')
C_TEXT = colors.HexColor('#374151')
C_GRAY = colors.HexColor('#6b7280')
C_LIGHT_GRAY = colors.HexColor('#9ca3af')
C_LIGHT_BG = colors.HexColor('#f9fafb')
C_WHITE = colors.white
C_GREEN = colors.HexColor('#059669')
C_GREEN_DARK = colors.HexColor('#047857')
C_GREEN_LIGHT = colors.HexColor('#d1fae5')
C_GREEN_XLIGHT = colors.HexColor('#ecfdf5')
C_RED = colors.HexColor('#dc2626')
C_RED_LIGHT = colors.HexColor('#fee2e2')
C_BORDER = colors.HexColor('#e5e7eb')
C_BORDER_LIGHT = colors.HexColor('#f3f4f6')
C_ACCENT = colors.HexColor('#7c3aed')
C_ACCENT_LIGHT = colors.HexColor('#ede9fe')
C_AMBER = colors.HexColor('#d97706')
C_AMBER_LIGHT = colors.HexColor('#fef3c7')

PAGE_W = A4[0]
CONTENT_W = PAGE_W - 36 * mm


def _colored_bar(width, height, color1, color2):
    d = Drawing(width, height)
    d.add(Rect(0, 0, width / 2, height, fillColor=color1, strokeColor=None, strokeWidth=0))
    d.add(Rect(width / 2, 0, width / 2, height, fillColor=color2, strokeColor=None, strokeWidth=0))
    return d


def generate_invoice_pdf(payment, invoice, office_name, currency_symbol,
                         logo_path=None, settings_obj=None,
                         lawyer_names=None):
    """Generate a premium invoice PDF. Returns temp file path.
    lawyer_names: list of str — office lawyer names shown under office name.
    """
    _register_fonts()

    if lawyer_names is None:
        lawyer_names = []

    tmp = tempfile.NamedTemporaryFile(suffix='.pdf', prefix='invoice_', delete=False)
    tmp_path = tmp.name
    tmp.close()

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=12 * mm, bottomMargin=14 * mm,
    )

    story = []
    cur = currency_symbol

    # Fetch extra office info
    office_phone = ''
    office_email = ''
    office_address = ''
    invoice_footer_text = ''
    if settings_obj:
        office_phone = getattr(settings_obj, 'phone', '') or ''
        office_email = getattr(settings_obj, 'email', '') or ''
        office_address = getattr(settings_obj, 'address', '') or ''
        invoice_footer_text = getattr(settings_obj, 'invoice_footer', '') or ''

    # ════════════════════════════════════════════════════════════════
    #  TOP ACCENT BAR
    # ════════════════════════════════════════════════════════════════
    bar = _colored_bar(CONTENT_W, 4, C_PRIMARY, C_ACCENT)
    story.append(bar)
    story.append(Spacer(1, 5 * mm))

    # ════════════════════════════════════════════════════════════════
    #  HEADER — Logo (left) | Office Name + Lawyers (right)
    # ════════════════════════════════════════════════════════════════
    inv_num = invoice.invoice_number if invoice else '—'
    invoice_date = str(invoice.invoice_date) if invoice else str(payment.payment_date)

    s_office = ParagraphStyle('Office', fontName='ArabicFontBold', fontSize=14, textColor=C_DARK, alignment=TA_RIGHT, leading=18)
    s_office_info = ParagraphStyle('OfficeInfo', fontName='ArabicFont', fontSize=7.5, textColor=C_GRAY, alignment=TA_RIGHT, leading=11)
    s_office_desc = ParagraphStyle('OfficeDesc', fontName='ArabicFont', fontSize=7.5, textColor=C_GRAY, alignment=TA_RIGHT, leading=10)
    s_lawyer_name = ParagraphStyle('LawyerName', fontName='ArabicFontBold', fontSize=8.5, textColor=C_DARK, alignment=TA_RIGHT, leading=12)
    s_inv_label = ParagraphStyle('InvL', fontName='ArabicFontBold', fontSize=16, textColor=C_PRIMARY, alignment=TA_RIGHT, leading=20)
    s_inv_num = ParagraphStyle('InvN', fontName='ArabicFontBold', fontSize=10, textColor=C_PRIMARY_DARK, alignment=TA_RIGHT, leading=14)
    s_inv_date = ParagraphStyle('InvD', fontName='ArabicFont', fontSize=8.5, textColor=C_GRAY, alignment=TA_RIGHT, leading=12)

    right_parts = []
    right_parts.append(Paragraph(_ar(office_name), s_office))

    if lawyer_names:
        right_parts.append(Spacer(1, 1 * mm))
        right_parts.append(Paragraph(_ar('للمحاماة والاستشارات القانونية'), s_office_desc))
        right_parts.append(Spacer(1, 0.5 * mm))
        for lname in lawyer_names:
            right_parts.append(Paragraph(_ar(f'المحامي / {lname}'), s_lawyer_name))

    info_lines = []
    if office_phone:
        info_lines.append(office_phone)
    if office_email:
        info_lines.append(office_email)
    if office_address:
        info_lines.append(office_address[:60])

    if info_lines:
        right_parts.append(Spacer(1, 1 * mm))
        for line in info_lines:
            right_parts.append(Paragraph(_ar(line), s_office_info))

    right_parts.append(Spacer(1, 3 * mm))
    right_parts.append(Paragraph(_ar('فاتورة'), s_inv_label))
    right_parts.append(Spacer(1, 1 * mm))
    right_parts.append(Paragraph(_ar(f'#{inv_num}'), s_inv_num))
    right_parts.append(Paragraph(_ar(f'التاريخ: {invoice_date}'), s_inv_date))

    right_col_w = CONTENT_W - 38 * mm
    right_table = Table([[item] for item in right_parts], colWidths=[right_col_w])
    right_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))

    has_logo = False
    logo_img = None
    if logo_path and os.path.isfile(logo_path):
        try:
            logo_img = Image(logo_path, width=28 * mm, height=28 * mm, kind='proportional')
            has_logo = True
        except Exception:
            pass

    if has_logo:
        logo_col_w = 38 * mm
        left_table = Table([[logo_img]], colWidths=[logo_col_w])
        left_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('TOPPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ]))
        header_data = [[left_table, right_table]]
        header_table = Table(header_data, colWidths=[logo_col_w, right_col_w])
    else:
        header_data = [[right_table]]
        header_table = Table(header_data, colWidths=[CONTENT_W])

    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 5 * mm))

    # Divider
    story.append(HRFlowable(width='100%', thickness=1.5, color=C_PRIMARY, spaceAfter=5 * mm))

    # ════════════════════════════════════════════════════════════════
    #  BILL TO / PAYMENT INFO — Two card-like boxes side by side
    # ════════════════════════════════════════════════════════════════
    client = payment.client
    client_name = f'{client.first_name} {client.last_name}'.strip() if client else '—'
    client_phone = client.phone if client else '—'
    client_number = getattr(client, 'client_number', '') or '—'
    case_title = ''
    if payment.case:
        case_title = payment.case.title or payment.case.case_number or ''
    lawyer_name = ''
    if client and hasattr(client, 'office_lawyer') and client.office_lawyer:
        lawyer_name = client.office_lawyer.name or ''

    s_box_title = ParagraphStyle('BoxT', fontName='ArabicFontBold', fontSize=9, textColor=C_PRIMARY, alignment=TA_RIGHT, leading=13)
    s_box_label = ParagraphStyle('BoxL', fontName='ArabicFont', fontSize=8, textColor=C_LIGHT_GRAY, alignment=TA_RIGHT, leading=11)
    s_box_val = ParagraphStyle('BoxV', fontName='ArabicFontBold', fontSize=8.5, textColor=C_DARK, alignment=TA_RIGHT, leading=12)

    # Client box
    client_rows = [
        [Paragraph(_ar('معلومات العميل'), s_box_title)],
        [Spacer(1, 1.5 * mm)],
        [Paragraph(_ar('الاسم'), s_box_label)],
        [Paragraph(_ar(client_name), s_box_val)],
        [Spacer(1, 1 * mm)],
        [Paragraph(_ar('رقم العميل'), s_box_label)],
        [Paragraph(_ar(client_number), s_box_val)],
        [Spacer(1, 1 * mm)],
        [Paragraph(_ar('الهاتف'), s_box_label)],
        [Paragraph(_ar(client_phone), s_box_val)],
    ]
    if lawyer_name:
        client_rows.append([Spacer(1, 1 * mm)])
        client_rows.append([Paragraph(_ar('المحامي المسؤول'), s_box_label)])
        client_rows.append([Paragraph(_ar(lawyer_name), s_box_val)])
    if case_title:
        client_rows.append([Spacer(1, 1 * mm)])
        client_rows.append([Paragraph(_ar('القضية'), s_box_label)])
        client_rows.append([Paragraph(_ar(case_title), s_box_val)])

    client_box = Table(client_rows, colWidths=[75 * mm])
    client_box.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), C_LIGHT_BG),
        ('ROUNDEDCORNERS', [6, 6, 6, 6]),
        ('BOX', (0, 0), (-1, -1), 0.75, C_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (0, 0), 8),
        ('BOTTOMPADDING', (0, -1), (-1, -1), 8),
    ]))

    # Payment box
    method_display = payment.get_payment_method_display()
    ref_num = payment.reference_number or '—'

    s_box_title_l = ParagraphStyle('BoxTL', fontName='ArabicFontBold', fontSize=9, textColor=C_GREEN_DARK, alignment=TA_RIGHT, leading=13)

    pay_rows = [
        [Paragraph(_ar('تفاصيل الدفع'), s_box_title_l)],
        [Spacer(1, 1.5 * mm)],
        [Paragraph(_ar('تاريخ الدفع'), s_box_label)],
        [Paragraph(_ar(str(payment.payment_date)), s_box_val)],
        [Spacer(1, 1 * mm)],
        [Paragraph(_ar('طريقة الدفع'), s_box_label)],
        [Paragraph(_ar(method_display), s_box_val)],
        [Spacer(1, 1 * mm)],
        [Paragraph(_ar('رقم المرجع'), s_box_label)],
        [Paragraph(_ar(ref_num), s_box_val)],
    ]

    pay_box = Table(pay_rows, colWidths=[75 * mm])
    pay_box.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), C_GREEN_XLIGHT),
        ('ROUNDEDCORNERS', [6, 6, 6, 6]),
        ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor('#a7f3d0')),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (0, 0), 8),
        ('BOTTOMPADDING', (0, -1), (-1, -1), 8),
    ]))

    boxes_data = [[pay_box, Spacer(4 * mm, 1), client_box]]
    boxes_table = Table(boxes_data, colWidths=[78 * mm, 5 * mm, 78 * mm])
    boxes_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(boxes_table)
    story.append(Spacer(1, 7 * mm))

    # ════════════════════════════════════════════════════════════════
    #  ITEMS TABLE — Premium design
    # ════════════════════════════════════════════════════════════════
    s_section = ParagraphStyle('Section', fontName='ArabicFontBold', fontSize=10.5, textColor=C_DARK, alignment=TA_RIGHT, spaceAfter=3 * mm)
    story.append(Paragraph(_ar('بنود الفاتورة'), s_section))

    s_th = ParagraphStyle('TH', fontName='ArabicFontBold', fontSize=8, textColor=C_WHITE, alignment=TA_CENTER)
    s_th_r = ParagraphStyle('THR', fontName='ArabicFontBold', fontSize=8, textColor=C_WHITE, alignment=TA_RIGHT)
    s_td = ParagraphStyle('TD', fontName='ArabicFont', fontSize=8.5, textColor=C_TEXT, alignment=TA_CENTER)
    s_td_r = ParagraphStyle('TDR', fontName='ArabicFont', fontSize=8.5, textColor=C_TEXT, alignment=TA_RIGHT)
    s_td_amount = ParagraphStyle('TDA', fontName='ArabicFontBold', fontSize=8.5, textColor=C_PRIMARY, alignment=TA_CENTER)

    header_row = [
        Paragraph(_ar('الإجمالي'), s_th),
        Paragraph(_ar('السعر'), s_th),
        Paragraph(_ar('الكمية'), s_th),
        Paragraph(_ar('الوصف'), s_th_r),
        Paragraph(_ar('م'), s_th),
    ]

    table_data = [header_row]

    items = invoice.items.all() if invoice else []
    if items:
        for idx, item in enumerate(items, 1):
            row = [
                Paragraph(_ar(f'{_fmt(item.total)} {cur}'), s_td_amount),
                Paragraph(_ar(f'{_fmt(item.unit_price)} {cur}'), s_td),
                Paragraph(_ar(str(item.quantity)), s_td),
                Paragraph(_ar(item.description), s_td_r),
                Paragraph(_ar(str(idx)), s_td),
            ]
            table_data.append(row)
    else:
        desc = payment.description or f'دفعة {payment.get_payment_method_display()}'
        row = [
            Paragraph(_ar(f'{_fmt(payment.amount)} {cur}'), s_td_amount),
            Paragraph(_ar(f'{_fmt(payment.amount)} {cur}'), s_td),
            Paragraph(_ar('1'), s_td),
            Paragraph(_ar(desc), s_td_r),
            Paragraph(_ar('1'), s_td),
        ]
        table_data.append(row)

    col_w = [32 * mm, 28 * mm, 18 * mm, 70 * mm, 10 * mm]
    items_table = Table(table_data, colWidths=col_w, repeatRows=1)

    ts = [
        ('BACKGROUND', (0, 0), (-1, 0), C_PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), C_WHITE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 7),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('BOX', (0, 0), (-1, -1), 0.75, C_BORDER),
        ('LINEBELOW', (0, 0), (-1, 0), 2, C_PRIMARY_DARK),
    ]
    for i in range(1, len(table_data)):
        bg = C_WHITE if i % 2 == 1 else C_LIGHT_BG
        ts.append(('BACKGROUND', (0, i), (-1, i), bg))
        ts.append(('LINEBELOW', (0, i), (-1, i), 0.4, C_BORDER_LIGHT))

    items_table.setStyle(TableStyle(ts))
    story.append(items_table)
    story.append(Spacer(1, 6 * mm))

    # ════════════════════════════════════════════════════════════════
    #  TOTALS — Right-aligned summary box
    # ════════════════════════════════════════════════════════════════
    subtotal = float(invoice.subtotal) if invoice else float(payment.amount)
    discount_pct = float(invoice.discount_percent) if invoice else 0
    tax_pct = float(invoice.tax_percent) if invoice else 0
    tax_amt = float(invoice.tax_amount) if invoice else 0
    total = float(invoice.total) if invoice else float(payment.amount)
    paid = float(payment.amount)

    s_tl = ParagraphStyle('TotL', fontName='ArabicFont', fontSize=9, textColor=C_GRAY, alignment=TA_RIGHT)
    s_tv = ParagraphStyle('TotV', fontName='ArabicFontBold', fontSize=9, textColor=C_TEXT, alignment=TA_LEFT)

    tot_rows = []
    tot_rows.append([
        Paragraph(_ar(f'{_fmt(subtotal)} {cur}'), s_tv),
        Paragraph(_ar('المجموع الفرعي'), s_tl),
    ])

    if discount_pct > 0:
        s_disc = ParagraphStyle('', fontName='ArabicFontBold', fontSize=9, textColor=C_AMBER, alignment=TA_LEFT)
        tot_rows.append([
            Paragraph(_ar(f'-{discount_pct:.1f}%'), s_disc),
            Paragraph(_ar('الخصم'), s_tl),
        ])

    if tax_pct > 0:
        s_tax = ParagraphStyle('', fontName='ArabicFontBold', fontSize=9, textColor=C_AMBER, alignment=TA_LEFT)
        tot_rows.append([
            Paragraph(_ar(f'{_fmt(tax_amt)} {cur} ({tax_pct:.1f}%)'), s_tax),
            Paragraph(_ar('الضريبة'), s_tl),
        ])

    # Grand total
    s_gt_l = ParagraphStyle('', fontName='ArabicFontBold', fontSize=12, textColor=C_PRIMARY_DARK, alignment=TA_RIGHT)
    s_gt_v = ParagraphStyle('', fontName='ArabicFontBold', fontSize=12, textColor=C_PRIMARY_DARK, alignment=TA_LEFT)
    tot_rows.append([
        Paragraph(_ar(f'{_fmt(total)} {cur}'), s_gt_v),
        Paragraph(_ar('الإجمالي المستحق'), s_gt_l),
    ])

    # Paid
    s_paid_l = ParagraphStyle('', fontName='ArabicFontBold', fontSize=10, textColor=C_GREEN, alignment=TA_RIGHT)
    s_paid_v = ParagraphStyle('', fontName='ArabicFontBold', fontSize=10, textColor=C_GREEN, alignment=TA_LEFT)
    tot_rows.append([
        Paragraph(_ar(f'{_fmt(paid)} {cur}'), s_paid_v),
        Paragraph(_ar('المبلغ المدفوع'), s_paid_l),
    ])

    # Case remaining
    has_case_summary = payment.case and payment.case.agreed_fee
    case_remaining = 0
    if has_case_summary:
        from django.db.models import Sum, Q
        from apps.payments.models import Payment as PaymentModel
        agreed = float(payment.case.agreed_fee or 0)
        case_total_paid = float(
            PaymentModel.objects.filter(
                Q(case=payment.case) | Q(invoice__case=payment.case)
            ).distinct().aggregate(s=Sum('amount'))['s'] or 0
        )
        case_remaining = agreed - case_total_paid

        tot_rows.append([
            Paragraph(_ar(f'{_fmt(agreed)} {cur}'), ParagraphStyle('', fontName='ArabicFont', fontSize=8.5, textColor=C_GRAY, alignment=TA_LEFT)),
            Paragraph(_ar('أتعاب القضية'), ParagraphStyle('', fontName='ArabicFont', fontSize=8.5, textColor=C_GRAY, alignment=TA_RIGHT)),
        ])

        r_color = C_RED if case_remaining > 0 else C_GREEN
        tot_rows.append([
            Paragraph(_ar(f'{_fmt(case_remaining)} {cur}'), ParagraphStyle('', fontName='ArabicFontBold', fontSize=9.5, textColor=r_color, alignment=TA_LEFT)),
            Paragraph(_ar('المتبقي على القضية'), ParagraphStyle('', fontName='ArabicFontBold', fontSize=9, textColor=r_color, alignment=TA_RIGHT)),
        ])

    tot_table = Table(tot_rows, colWidths=[45 * mm, 45 * mm])

    tot_style_cmds = [
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]

    # Separate normal rows from grand total
    grand_idx = len(tot_rows) - 1 - (3 if has_case_summary else 1)
    for i in range(len(tot_rows)):
        if i < grand_idx:
            tot_style_cmds.append(('LINEBELOW', (0, i), (-1, i), 0.4, C_BORDER))

    # Grand total highlight
    tot_style_cmds.append(('BACKGROUND', (0, grand_idx), (-1, grand_idx), C_PRIMARY_XLIGHT))
    tot_style_cmds.append(('TOPPADDING', (0, grand_idx), (-1, grand_idx), 8))
    tot_style_cmds.append(('BOTTOMPADDING', (0, grand_idx), (-1, grand_idx), 8))
    tot_style_cmds.append(('LINEABOVE', (0, grand_idx), (-1, grand_idx), 1.5, C_PRIMARY))

    # Paid highlight
    paid_idx = grand_idx + 1
    tot_style_cmds.append(('BACKGROUND', (0, paid_idx), (-1, paid_idx), C_GREEN_XLIGHT))

    # Remaining highlight
    if has_case_summary:
        rem_idx = len(tot_rows) - 1
        rem_bg = C_RED_LIGHT if case_remaining > 0 else C_GREEN_LIGHT
        tot_style_cmds.append(('BACKGROUND', (0, rem_idx), (-1, rem_idx), rem_bg))
        tot_style_cmds.append(('LINEABOVE', (0, rem_idx - 1), (-1, rem_idx - 1), 0.4, C_BORDER))

    tot_style_cmds.append(('BOX', (0, 0), (-1, -1), 0.75, C_BORDER))
    tot_style_cmds.append(('ROUNDEDCORNERS', [6, 6, 6, 6]))

    tot_table.setStyle(TableStyle(tot_style_cmds))

    # Align totals to the left (RTL visual right)
    spacer_w = CONTENT_W - 95 * mm
    wrapper = Table([[Spacer(spacer_w, 1), tot_table]], colWidths=[spacer_w, 95 * mm])
    wrapper.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(wrapper)
    story.append(Spacer(1, 7 * mm))

    # ════════════════════════════════════════════════════════════════
    #  PAYMENT CONFIRMATION BANNER
    # ════════════════════════════════════════════════════════════════
    s_confirm = ParagraphStyle('Confirm', fontName='ArabicFontBold', fontSize=11, textColor=C_GREEN_DARK, alignment=TA_CENTER)
    s_confirm_sub = ParagraphStyle('ConfirmSub', fontName='ArabicFont', fontSize=8, textColor=C_GREEN, alignment=TA_CENTER)

    confirm_rows = [
        [Paragraph(_ar('تم استلام المبلغ بنجاح'), s_confirm)],
        [Paragraph(_ar(f'بتاريخ {payment.payment_date} — {method_display}'), s_confirm_sub)],
    ]
    confirm_table = Table(confirm_rows, colWidths=[CONTENT_W - 20 * mm])
    confirm_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), C_GREEN_XLIGHT),
        ('ROUNDEDCORNERS', [8, 8, 8, 8]),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#86efac')),
        ('TOPPADDING', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, -1), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ]))

    # Center the banner
    banner_wrap = Table([[confirm_table]], colWidths=[CONTENT_W])
    banner_wrap.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER')]))
    story.append(banner_wrap)
    story.append(Spacer(1, 6 * mm))

    # ════════════════════════════════════════════════════════════════
    #  NOTES
    # ════════════════════════════════════════════════════════════════
    if payment.notes:
        story.append(Paragraph(_ar('ملاحظات'), s_section))
        s_notes = ParagraphStyle('Notes', fontName='ArabicFont', fontSize=8.5, textColor=C_TEXT, alignment=TA_RIGHT, leading=13)
        notes_data = [[Paragraph(_ar(payment.notes), s_notes)]]
        notes_table = Table(notes_data, colWidths=[CONTENT_W])
        notes_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), C_AMBER_LIGHT),
            ('ROUNDEDCORNERS', [6, 6, 6, 6]),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#fcd34d')),
        ]))
        story.append(notes_table)
        story.append(Spacer(1, 5 * mm))

    # ════════════════════════════════════════════════════════════════
    #  FOOTER
    # ════════════════════════════════════════════════════════════════
    story.append(HRFlowable(width='100%', thickness=0.5, color=C_BORDER, spaceAfter=3 * mm))

    s_footer = ParagraphStyle('Footer', fontName='ArabicFont', fontSize=7.5, textColor=C_LIGHT_GRAY, alignment=TA_CENTER, leading=11)
    s_thanks = ParagraphStyle('Thanks', fontName='ArabicFontBold', fontSize=10, textColor=C_ACCENT, alignment=TA_CENTER)

    today_str = date.today().strftime('%Y/%m/%d')

    if invoice_footer_text:
        story.append(Paragraph(_ar(invoice_footer_text), s_footer))
        story.append(Spacer(1, 1.5 * mm))

    footer_line = f'تم إنشاء هذه الفاتورة آلياً بواسطة {office_name} بتاريخ {today_str}'
    story.append(Paragraph(_ar(footer_line), s_footer))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(_ar('شكراً لتعاملكم معنا'), s_thanks))

    # Bottom accent bar
    story.append(Spacer(1, 4 * mm))
    story.append(_colored_bar(CONTENT_W, 3, C_ACCENT, C_PRIMARY))

    # ─── Build PDF ───
    doc.build(story)
    with open(tmp_path, 'wb') as f:
        f.write(buf.getvalue())

    logger.info('Invoice PDF generated: %s', tmp_path)
    return tmp_path
