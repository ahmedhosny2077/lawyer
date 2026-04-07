from .models import OfficeSettings


def sidebar_settings(request):
    """Inject office + sidebar settings into every template context."""
    try:
        s = OfficeSettings.get_solo()
    except Exception:
        return {}

    base = {
        'office': s,
        'office_name': s.office_name or 'LexOffice Pro',
        'office_name_en': s.office_name_en or 'LexOffice Pro',
        'office_phone': s.phone or '',
        'office_email': s.email or '',
        'office_address': s.address or '',
        'office_logo': s.office_logo if s.office_logo else None,
        'office_currency': s.currency or 'SAR',
        'office_currency_symbol': s.currency_symbol or 'ر.س',
        'office_tax_rate': s.tax_rate or 0,
        'office_tax_number': s.tax_number or '',
        'default_country_code': s.whatsapp_country_code or '+965',
    }

    if not request.user.is_authenticated:
        return base

    base.update({
        'sb_bg_color': s.sidebar_bg_color or '#1e293b',
        'sb_bg_color_dark': s.sidebar_bg_color_dark or '#0f172a',
        'sb_font_size': s.sidebar_font_size or 'sm',
        'sb_icon_size': s.sidebar_icon_size or '5',
        'sb_show_logo_text': s.sidebar_show_logo_text,
        'sb_show_user_email': s.sidebar_show_user_email,
        'sb_show_user_role': s.sidebar_show_user_role,
        'sb_active_color': s.sidebar_active_color or '#2563eb',
        'sb_hover_opacity': s.sidebar_hover_opacity or 8,
        'sb_border_radius': s.sidebar_border_radius or 'xl',
        'sb_collapsed_default': s.sidebar_collapsed_default,
        'sb_text_color': s.sidebar_text_color or '#ffffff',
        'sb_text_color_dark': s.sidebar_text_color_dark or '#ffffff',
    })
    return base
