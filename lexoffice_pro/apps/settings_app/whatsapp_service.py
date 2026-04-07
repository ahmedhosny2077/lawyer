"""
WhatsApp messaging service supporting multiple providers.
Providers: t7km, fonnte, ultramsg, custom
"""
import base64
import logging
import os
import re
import threading

import requests

logger = logging.getLogger(__name__)

TEXT_TIMEOUT = 30
FILE_TIMEOUT = 60


# ─── Phone Normalization ─────────────────────────────────────────────

def normalize_phone(phone: str, country_code: str = '965') -> str:
    if not phone:
        return ''
    cleaned = re.sub(r'[\s()\-+]', '', str(phone))
    if cleaned.startswith('00'):
        cleaned = cleaned[2:]
    cc = re.sub(r'[^0-9]', '', str(country_code))
    if cleaned.startswith('0') and len(cleaned) > 1:
        cleaned = cc + cleaned[1:]
    elif not cleaned.startswith(cc):
        cleaned = cc + cleaned
    return cleaned


# ─── Per-Provider: Text Messages ─────────────────────────────────────

def _send_t7km(phone, message, token, **_):
    resp = requests.post(
        'https://wac.t7km.com/api/whats/sendMessage',
        json={'number': phone, 'message': message},
        headers={'X-API-Key': token, 'Content-Type': 'application/json'},
        timeout=TEXT_TIMEOUT,
    )
    data = resp.json()
    ok = data.get('isSuccess', False)
    return ok, data


def _send_fonnte(phone, message, token, **_):
    resp = requests.post(
        'https://api.fonnte.com/send',
        data={'target': phone, 'message': message},
        headers={'Authorization': token},
        timeout=TEXT_TIMEOUT,
    )
    data = resp.json()
    ok = data.get('status', False)
    return ok, data


def _send_ultramsg(phone, message, token, instance_id='', **_):
    resp = requests.post(
        f'https://api.ultramsg.com/{instance_id}/messages/chat',
        data={'token': token, 'to': phone, 'body': message},
        headers={'Content-Type': 'application/x-www-form-urlencoded'},
        timeout=TEXT_TIMEOUT,
    )
    data = resp.json()
    ok = str(data.get('sent', '')).lower() == 'true'
    return ok, data


def _send_custom(phone, message, token, api_url='', **_):
    resp = requests.post(
        api_url,
        json={'phone': phone, 'message': message},
        headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'},
        timeout=TEXT_TIMEOUT,
    )
    ok = 200 <= resp.status_code < 300
    try:
        data = resp.json()
    except Exception:
        data = {'status_code': resp.status_code, 'text': resp.text[:500]}
    return ok, data


# ─── Per-Provider: Document Messages ─────────────────────────────────

def _file_to_bytes(file_path):
    if isinstance(file_path, bytes):
        return file_path
    if isinstance(file_path, str) and file_path.startswith('data:'):
        header, b64_data = file_path.split(',', 1)
        return base64.b64decode(b64_data)
    with open(file_path, 'rb') as f:
        return f.read()


def _file_to_base64_uri(file_path, mime='application/pdf'):
    raw = _file_to_bytes(file_path)
    b64 = base64.b64encode(raw).decode()
    return f'data:{mime};base64,{b64}'


def _send_doc_t7km(phone, file_path, filename, caption, token, **_):
    file_bytes = _file_to_bytes(file_path)
    resp = requests.post(
        'https://wac.t7km.com/api/whats/sendMessageWithMedia',
        headers={'X-API-Key': token},
        data={
            'Number': phone,
            'Message': caption,
            'FileNameAppearsInWhatsMessage': filename,
        },
        files={'File': (filename, file_bytes)},
        timeout=FILE_TIMEOUT,
    )
    data = resp.json()
    ok = data.get('isSuccess', False)
    return ok, data


def _send_doc_ultramsg(phone, file_path, filename, caption, token, instance_id='', **_):
    b64_uri = _file_to_base64_uri(file_path)
    resp = requests.post(
        f'https://api.ultramsg.com/{instance_id}/messages/document',
        data={
            'token': token,
            'to': phone,
            'document': b64_uri,
            'filename': filename,
            'caption': caption,
        },
        timeout=FILE_TIMEOUT,
    )
    data = resp.json()
    ok = str(data.get('sent', '')).lower() == 'true'
    return ok, data


def _upload_to_tmpfiles(file_path):
    """Upload file to tmpfiles.org and return public URL (for Fonnte)."""
    file_bytes = _file_to_bytes(file_path)
    resp = requests.post(
        'https://tmpfiles.org/api/v1/upload',
        files={'file': ('file.pdf', file_bytes)},
        timeout=FILE_TIMEOUT,
    )
    data = resp.json()
    url = data.get('data', {}).get('url', '')
    if url:
        url = url.replace('tmpfiles.org/', 'tmpfiles.org/dl/')
    return url


def _send_doc_fonnte(phone, file_path, filename, caption, token, **_):
    public_url = _upload_to_tmpfiles(file_path)
    if not public_url:
        return False, {'error': 'Failed to upload file to tmpfiles.org'}
    resp = requests.post(
        'https://api.fonnte.com/send',
        data={
            'target': phone,
            'message': caption,
            'url': public_url,
            'filename': filename,
        },
        headers={'Authorization': token},
        timeout=FILE_TIMEOUT,
    )
    data = resp.json()
    ok = data.get('status', False)
    return ok, data


def _send_doc_custom(phone, file_path, filename, caption, token, api_url='', **_):
    file_bytes = _file_to_bytes(file_path)
    resp = requests.post(
        api_url,
        data={
            'phone': phone,
            'message': caption,
            'filename': filename,
        },
        files={'file': (filename, file_bytes)},
        headers={'Authorization': f'Bearer {token}'},
        timeout=FILE_TIMEOUT,
    )
    ok = 200 <= resp.status_code < 300
    try:
        data = resp.json()
    except Exception:
        data = {'status_code': resp.status_code}
    return ok, data


# ─── Provider Dispatch Maps ──────────────────────────────────────────

TEXT_PROVIDERS = {
    't7km': _send_t7km,
    'fonnte': _send_fonnte,
    'ultramsg': _send_ultramsg,
    'custom': _send_custom,
}

DOC_PROVIDERS = {
    't7km': _send_doc_t7km,
    'fonnte': _send_doc_fonnte,
    'ultramsg': _send_doc_ultramsg,
    'custom': _send_doc_custom,
}


# ─── Main API ────────────────────────────────────────────────────────

def _get_settings():
    from apps.settings_app.models import OfficeSettings
    return OfficeSettings.get_solo()


def _build_kwargs(office):
    return {
        'token': office.whatsapp_api_token,
        'instance_id': office.whatsapp_instance_id,
        'api_url': office.whatsapp_custom_api_url,
    }


def send_whatsapp(phone, message, settings=None, country_code=None, background=False):
    """
    Send a text WhatsApp message.
    If background=True, runs in a daemon thread (pass only strings).
    Returns (success: bool, response_data: dict) when foreground.
    """
    if background:
        t = threading.Thread(
            target=_send_whatsapp_sync,
            args=(str(phone), str(message)),
            kwargs={'country_code_override': str(country_code or '')},
            daemon=True,
        )
        t.start()
        return True, {'status': 'queued_in_background'}

    return _send_whatsapp_sync(phone, message, settings=settings, country_code_override=country_code)


def _send_whatsapp_sync(phone, message, settings=None, country_code_override=None):
    try:
        office = settings or _get_settings()
        if not office.whatsapp_enabled:
            return False, {'error': 'واتساب غير مفعّل'}
        if not office.whatsapp_api_token:
            return False, {'error': 'مفتاح API غير موجود'}

        cc = country_code_override or office.whatsapp_country_code or '965'
        normalized = normalize_phone(phone, cc)

        provider = office.whatsapp_provider or 't7km'
        send_fn = TEXT_PROVIDERS.get(provider)
        if not send_fn:
            return False, {'error': f'مزود غير مدعوم: {provider}'}

        kwargs = _build_kwargs(office)
        ok, data = send_fn(normalized, message, **kwargs)

        if not ok:
            _enqueue(normalized, message, cc, str(data))

        logger.info('WhatsApp %s → %s: %s', provider, normalized, 'OK' if ok else 'FAIL')
        return ok, data

    except requests.Timeout:
        _enqueue(phone, message, country_code_override or '', 'Timeout')
        logger.error('WhatsApp send timeout for %s', phone)
        return False, {'error': 'انتهت مهلة الاتصال'}
    except Exception as e:
        _enqueue(phone, message, country_code_override or '', str(e))
        logger.exception('WhatsApp send error for %s', phone)
        return False, {'error': str(e)}


def send_whatsapp_document(phone, file_path, filename, caption='',
                           settings=None, country_code=None, background=False):
    if background:
        t = threading.Thread(
            target=_send_doc_sync,
            args=(str(phone), str(file_path), str(filename), str(caption)),
            kwargs={'country_code_override': str(country_code or '')},
            daemon=True,
        )
        t.start()
        return True, {'status': 'queued_in_background'}

    return _send_doc_sync(phone, file_path, filename, caption, settings=settings, country_code_override=country_code)


def _send_doc_sync(phone, file_path, filename, caption='',
                   settings=None, country_code_override=None):
    try:
        office = settings or _get_settings()
        if not office.whatsapp_enabled:
            return False, {'error': 'واتساب غير مفعّل'}
        if not office.whatsapp_api_token:
            return False, {'error': 'مفتاح API غير موجود'}

        cc = country_code_override or office.whatsapp_country_code or '965'
        normalized = normalize_phone(phone, cc)

        provider = office.whatsapp_provider or 't7km'
        doc_fn = DOC_PROVIDERS.get(provider)
        if not doc_fn:
            return False, {'error': f'مزود غير مدعوم: {provider}'}

        kwargs = _build_kwargs(office)
        ok, data = doc_fn(normalized, file_path, filename, caption, **kwargs)

        if not ok and caption:
            logger.warning('WhatsApp doc failed for %s, falling back to text', normalized)
            return _send_whatsapp_sync(phone, caption, settings=office, country_code_override=cc)

        logger.info('WhatsApp doc %s → %s: %s', provider, normalized, 'OK' if ok else 'FAIL')
        return ok, data

    except requests.Timeout:
        logger.error('WhatsApp doc timeout for %s, falling back to text', phone)
        if caption:
            return _send_whatsapp_sync(phone, caption, settings=settings, country_code_override=country_code_override)
        return False, {'error': 'انتهت مهلة الاتصال'}
    except Exception as e:
        logger.exception('WhatsApp doc error for %s', phone)
        if caption:
            return _send_whatsapp_sync(phone, caption, settings=settings, country_code_override=country_code_override)
        return False, {'error': str(e)}


# ─── Offline Queue Helpers ───────────────────────────────────────────

def _enqueue(phone, message, country_code, error=''):
    try:
        from apps.settings_app.models import WhatsAppQueue
        WhatsAppQueue.objects.create(
            phone=phone, message=message,
            country_code=country_code, last_error=error[:500],
        )
    except Exception:
        logger.exception('Failed to enqueue WhatsApp message')


def flush_offline_queue(max_attempts=5):
    from apps.settings_app.models import WhatsAppQueue
    pending = WhatsAppQueue.objects.filter(
        sent=False, attempts__lt=max_attempts,
    ).order_by('created_at')[:50]

    results = {'sent': 0, 'failed': 0}
    for item in pending:
        ok, data = send_whatsapp(item.phone, item.message, country_code=item.country_code)
        item.attempts += 1
        if ok:
            item.sent = True
            results['sent'] += 1
        else:
            item.last_error = str(data)[:500]
            results['failed'] += 1
        item.save()

    return results
