def generate_client_number():
    """يُنشئ رقم عميل تسلسلي بصيغة CL##### بناءً على آخر عميل مسجّل."""
    from .models import Client

    last = Client.objects.order_by('-created_at').first()
    if not last or not last.client_number:
        return 'CL00001'
    try:
        suffix = last.client_number.replace('CL', '', 1).strip()
        num = int(suffix) + 1
    except ValueError:
        num = 1
    return f'CL{num:05d}'
