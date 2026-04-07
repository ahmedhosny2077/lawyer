import logging
import random
import secrets
import string

from django.core.cache import cache
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib import messages
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from django.views.generic import ListView, UpdateView
from django.urls import reverse_lazy
from .models import User
from .forms import LoginForm, UserProfileForm, ChangePasswordForm, UserRegistrationForm

logger = logging.getLogger(__name__)

MAX_LOGIN_ATTEMPTS = 5
LOGIN_LOCKOUT_SECONDS = 900  # 15 minutes
MAX_OTP_ATTEMPTS = 5
OTP_LOCKOUT_SECONDS = 600  # 10 minutes


def _get_client_ip(request):
    xff = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if xff:
        return xff.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


def _generate_otp(length=6):
    return ''.join(secrets.choice(string.digits) for _ in range(length))


def _check_rate_limit(cache_key, max_attempts, lockout_seconds):
    """Returns (is_blocked, attempts_left). Increments counter if not blocked."""
    attempts = cache.get(cache_key, 0)
    if attempts >= max_attempts:
        return True, 0
    return False, max_attempts - attempts


def _increment_rate_limit(cache_key, lockout_seconds):
    attempts = cache.get(cache_key, 0)
    cache.set(cache_key, attempts + 1, lockout_seconds)


def _reset_rate_limit(cache_key):
    cache.delete(cache_key)


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    ip = _get_client_ip(request)
    lockout_key = f'login_lockout:{ip}'

    blocked, _ = _check_rate_limit(lockout_key, MAX_LOGIN_ATTEMPTS, LOGIN_LOCKOUT_SECONDS)
    if blocked:
        messages.error(request, f'تم تجاوز الحد الأقصى لمحاولات الدخول. يرجى المحاولة بعد {LOGIN_LOCKOUT_SECONDS // 60} دقيقة.')
        return render(request, 'accounts/login.html', {'form': LoginForm(request)})

    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            _reset_rate_limit(lockout_key)
            login(request, user)
            request.session['show_login_welcome'] = True
            request.session['login_user_display'] = user.get_full_name() or user.username
            _send_login_whatsapp(request, user)
            next_url = request.GET.get('next', '')
            if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
                next_url = 'dashboard:index'
            return redirect(next_url)
        else:
            _increment_rate_limit(lockout_key, LOGIN_LOCKOUT_SECONDS)

    return render(request, 'accounts/login.html', {'form': form})


def _send_login_whatsapp(request, user):
    try:
        phone = getattr(user, 'phone', '')
        if not phone:
            return
        from apps.settings_app.models import OfficeSettings
        office = OfficeSettings.get_solo()
        office_name = office.office_name or 'LexOffice Pro'

        now = timezone.localtime().strftime('%Y-%m-%d %I:%M:%S %p')
        user_display = user.get_full_name() or user.username
        role = user.get_role_display() if hasattr(user, 'get_role_display') else user.role

        from apps.settings_app.models import MessageTemplate
        msg = MessageTemplate.render(
            'login_success',
            user_name=user_display, office_name=office_name,
            login_time=now, username=user.username, role=role,
        )
        from apps.settings_app.whatsapp_service import send_whatsapp
        send_whatsapp(phone, msg, background=True)
    except Exception:
        logger.exception('Failed to send login WhatsApp for user %s', user.pk)


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'تم تسجيل الخروج')
    return redirect('accounts:login')


@login_required
def profile_view(request):
    form = UserProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'تم تحديث الملف الشخصي بنجاح')
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def change_password_view(request):
    form = ChangePasswordForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        if not request.user.check_password(form.cleaned_data['old_password']):
            messages.error(request, 'كلمة المرور الحالية غير صحيحة')
        else:
            new_pw = form.cleaned_data['new_password1']
            try:
                validate_password(new_pw, request.user)
            except ValidationError as e:
                for msg in e.messages:
                    messages.error(request, msg)
                return render(request, 'accounts/change_password.html', {'form': form})
            request.user.set_password(new_pw)
            request.user.save()
            update_session_auth_hash(request, request.user)
            messages.success(request, 'تم تغيير كلمة المرور بنجاح')
            return redirect('accounts:profile')
    return render(request, 'accounts/change_password.html', {'form': form})


class UserListView(LoginRequiredMixin, ListView):
    model = User
    template_name = 'accounts/user_list.html'
    context_object_name = 'users'
    paginate_by = 20

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_staff and not request.user.is_superuser:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        qs = super().get_queryset()
        role = self.request.GET.get('role')
        search = self.request.GET.get('search')
        if role:
            qs = qs.filter(role=role)
        if search:
            from django.db.models import Q
            qs = qs.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(email__icontains=search) |
                Q(phone__icontains=search)
            )
        return qs.order_by('-created_at')


@require_POST
@login_required
def clear_login_welcome(request):
    request.session.pop('show_login_welcome', None)
    request.session.pop('login_user_display', None)
    return JsonResponse({'ok': True})


# ── WhatsApp OTP Login ──────────────────────────────────────────────

@require_POST
def whatsapp_send_otp(request):
    """Send a 6-digit OTP to the user's phone via WhatsApp."""
    import json

    ip = _get_client_ip(request)
    rate_key = f'otp_send:{ip}'
    blocked, _ = _check_rate_limit(rate_key, MAX_OTP_ATTEMPTS, OTP_LOCKOUT_SECONDS)
    if blocked:
        return JsonResponse({'ok': False, 'error': 'تم تجاوز الحد الأقصى للمحاولات. يرجى الانتظار.'})

    try:
        body = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        body = request.POST
    phone = (body.get('phone') or '').strip()
    if not phone:
        return JsonResponse({'ok': False, 'error': 'أدخل رقم الهاتف'})

    _increment_rate_limit(rate_key, OTP_LOCKOUT_SECONDS)

    user = User.objects.filter(phone__iendswith=phone[-9:], is_active=True).first()
    if not user:
        return JsonResponse({'ok': False, 'error': 'إذا كان الرقم مسجلاً، سيتم إرسال رمز التحقق'})

    otp = _generate_otp()
    request.session['wa_otp'] = otp
    request.session['wa_otp_phone'] = phone
    request.session['wa_otp_user_id'] = str(user.pk)
    request.session['wa_otp_ts'] = timezone.now().isoformat()
    request.session['wa_otp_attempts'] = 0

    from apps.settings_app.models import OfficeSettings, MessageTemplate
    _office_name = OfficeSettings.get_solo().office_name or 'LexOffice Pro'
    msg = MessageTemplate.render('otp_login', office_name=_office_name, otp=otp)
    try:
        from apps.settings_app.whatsapp_service import send_whatsapp
        send_whatsapp(user.phone, msg, background=True)
    except Exception:
        logger.exception('Failed to send OTP WhatsApp')
        return JsonResponse({'ok': False, 'error': 'فشل إرسال الرسالة، تحقق من إعدادات الواتساب'})

    return JsonResponse({'ok': True, 'message': 'إذا كان الرقم مسجلاً، سيتم إرسال رمز التحقق'})


@require_POST
def whatsapp_verify_otp(request):
    """Verify the OTP and log the user in."""
    import json
    try:
        body = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        body = request.POST
    otp_input = (body.get('otp') or '').strip()
    if not otp_input:
        return JsonResponse({'ok': False, 'error': 'أدخل رمز التحقق'})

    saved_otp = request.session.get('wa_otp')
    saved_ts = request.session.get('wa_otp_ts')
    user_id = request.session.get('wa_otp_user_id')

    if not saved_otp or not user_id:
        return JsonResponse({'ok': False, 'error': 'انتهت صلاحية الرمز، أعد المحاولة'})

    otp_attempts = request.session.get('wa_otp_attempts', 0)
    if otp_attempts >= MAX_OTP_ATTEMPTS:
        for k in ('wa_otp', 'wa_otp_phone', 'wa_otp_user_id', 'wa_otp_ts', 'wa_otp_attempts'):
            request.session.pop(k, None)
        return JsonResponse({'ok': False, 'error': 'تم تجاوز عدد المحاولات. أعد إرسال الرمز.'})

    from datetime import datetime, timedelta
    try:
        ts = datetime.fromisoformat(saved_ts)
        if timezone.now() - ts > timedelta(minutes=5):
            for k in ('wa_otp', 'wa_otp_phone', 'wa_otp_user_id', 'wa_otp_ts', 'wa_otp_attempts'):
                request.session.pop(k, None)
            return JsonResponse({'ok': False, 'error': 'انتهت صلاحية الرمز، أعد الإرسال'})
    except Exception:
        pass

    if not secrets.compare_digest(otp_input, saved_otp):
        request.session['wa_otp_attempts'] = otp_attempts + 1
        remaining = MAX_OTP_ATTEMPTS - otp_attempts - 1
        return JsonResponse({'ok': False, 'error': f'رمز التحقق غير صحيح. متبقي {remaining} محاولات.'})

    user = User.objects.filter(pk=user_id, is_active=True).first()
    if not user:
        return JsonResponse({'ok': False, 'error': 'الحساب غير موجود أو معطل'})

    for k in ('wa_otp', 'wa_otp_phone', 'wa_otp_user_id', 'wa_otp_ts', 'wa_otp_attempts'):
        request.session.pop(k, None)

    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
    request.session['show_login_welcome'] = True
    request.session['login_user_display'] = user.get_full_name() or user.username

    return JsonResponse({'ok': True, 'redirect': '/'})


# ── Forgot Password via WhatsApp ────────────────────────────────────

@require_POST
def forgot_password_send(request):
    """Send a password-reset OTP via WhatsApp."""
    import json

    ip = _get_client_ip(request)
    rate_key = f'fp_send:{ip}'
    blocked, _ = _check_rate_limit(rate_key, MAX_OTP_ATTEMPTS, OTP_LOCKOUT_SECONDS)
    if blocked:
        return JsonResponse({'ok': False, 'error': 'تم تجاوز الحد الأقصى للمحاولات. يرجى الانتظار.'})

    try:
        body = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        body = request.POST
    phone = (body.get('phone') or '').strip()
    if not phone:
        return JsonResponse({'ok': False, 'error': 'أدخل رقم الهاتف'})

    _increment_rate_limit(rate_key, OTP_LOCKOUT_SECONDS)

    generic_msg = 'إذا كان الرقم مسجلاً، سيتم إرسال رمز التحقق'

    user = User.objects.filter(phone__iendswith=phone[-9:], is_active=True).first()
    if not user:
        return JsonResponse({'ok': True, 'message': generic_msg})

    otp = _generate_otp()
    request.session['fp_otp'] = otp
    request.session['fp_phone'] = phone
    request.session['fp_user_id'] = str(user.pk)
    request.session['fp_otp_ts'] = timezone.now().isoformat()
    request.session['fp_otp_attempts'] = 0

    from apps.settings_app.models import OfficeSettings, MessageTemplate
    _office_name = OfficeSettings.get_solo().office_name or 'LexOffice Pro'
    msg = MessageTemplate.render('otp_forgot_password', office_name=_office_name, otp=otp)
    try:
        from apps.settings_app.whatsapp_service import send_whatsapp
        send_whatsapp(user.phone, msg, background=True)
    except Exception:
        logger.exception('Failed to send forgot-password OTP')
        return JsonResponse({'ok': False, 'error': 'فشل إرسال الرسالة'})

    return JsonResponse({'ok': True, 'message': generic_msg})


@require_POST
def forgot_password_verify(request):
    """Verify OTP and reset the user's password."""
    import json
    try:
        body = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        body = request.POST
    otp_input = (body.get('otp') or '').strip()
    new_password = (body.get('new_password') or '').strip()

    if not otp_input:
        return JsonResponse({'ok': False, 'error': 'أدخل رمز التحقق'})
    if not new_password:
        return JsonResponse({'ok': False, 'error': 'أدخل كلمة المرور الجديدة'})

    saved_otp = request.session.get('fp_otp')
    user_id = request.session.get('fp_user_id')
    saved_ts = request.session.get('fp_otp_ts')
    session_keys = ('fp_otp', 'fp_phone', 'fp_user_id', 'fp_otp_ts', 'fp_otp_attempts')

    if not saved_otp or not user_id:
        return JsonResponse({'ok': False, 'error': 'انتهت صلاحية الرمز، أعد المحاولة'})

    fp_attempts = request.session.get('fp_otp_attempts', 0)
    if fp_attempts >= MAX_OTP_ATTEMPTS:
        for k in session_keys:
            request.session.pop(k, None)
        return JsonResponse({'ok': False, 'error': 'تم تجاوز عدد المحاولات. أعد إرسال الرمز.'})

    from datetime import datetime, timedelta
    try:
        ts = datetime.fromisoformat(saved_ts)
        if timezone.now() - ts > timedelta(minutes=5):
            for k in session_keys:
                request.session.pop(k, None)
            return JsonResponse({'ok': False, 'error': 'انتهت صلاحية الرمز'})
    except Exception:
        pass

    if not secrets.compare_digest(otp_input, saved_otp):
        request.session['fp_otp_attempts'] = fp_attempts + 1
        remaining = MAX_OTP_ATTEMPTS - fp_attempts - 1
        return JsonResponse({'ok': False, 'error': f'رمز التحقق غير صحيح. متبقي {remaining} محاولات.'})

    user = User.objects.filter(pk=user_id, is_active=True).first()
    if not user:
        return JsonResponse({'ok': False, 'error': 'الحساب غير موجود'})

    try:
        validate_password(new_password, user)
    except ValidationError as e:
        return JsonResponse({'ok': False, 'error': ' '.join(e.messages)})

    user.set_password(new_password)
    user.save()

    for k in session_keys:
        request.session.pop(k, None)

    return JsonResponse({'ok': True, 'message': 'تم تغيير كلمة المرور بنجاح، يمكنك تسجيل الدخول الآن'})
