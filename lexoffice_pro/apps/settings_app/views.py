import csv
import datetime
import glob
import os
import shutil

from django.conf import settings as django_settings
from django.contrib import messages
from django.contrib.auth import get_user_model, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.contenttypes.models import ContentType
from django.db import connection
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import ListView, TemplateView
from django.views.generic.edit import UpdateView

from .forms import (
    AppSettingsForm,
    BackupSettingsForm,
    CaseCategoryForm,
    CourtListForm,
    EmployeeForm,
    InvoiceSettingsForm,
    InvoiceTemplateForm,
    LawyerForm,
    LicenseForm,
    SessionTypeForm,
    UserCreateForm,
    UserEditForm,
    WhatsAppSettingsForm,
    WorkingHoursForm,
)
from .models import (
    ActivityLog, CaseCategory, CourtList, Employee, InvoiceTemplate, Lawyer,
    MessageTemplate, MESSAGE_TEMPLATE_DEFAULTS, VARIABLE_DESCRIPTIONS,
    OfficeSettings, SessionType,
)

User = get_user_model()


class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_staff


class SuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_superuser


class SettingsTabMixin:
    """Restrict access to a settings sub-tab based on UserSettingsTabPermission."""
    settings_tab = None

    def dispatch(self, request, *args, **kwargs):
        if self.settings_tab and not request.user.has_settings_tab_perm(self.settings_tab):
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


# ─── Settings Index (Grid of Cards) ───

class SettingsIndexView(LoginRequiredMixin, StaffRequiredMixin, TemplateView):
    template_name = 'settings_app/index.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        office = OfficeSettings.get_solo()
        ctx['office'] = office
        ctx['user_count'] = User.objects.filter(is_active=True).count()
        ctx['license_status'] = office.license_status
        days_left = None
        if office.license_expiry_date:
            days_left = (office.license_expiry_date - datetime.date.today()).days
        ctx['license_days_left'] = days_left

        backup_dir = os.path.join(django_settings.BASE_DIR, 'backups')
        db_path = str(django_settings.DATABASES.get('default', {}).get('NAME', ''))
        db_size = 0
        if db_path and os.path.exists(db_path):
            db_size = os.path.getsize(db_path)
        ctx['db_size_kb'] = round(db_size / 1024, 1) if db_size else 0
        return ctx


# ─── App Settings ───

class AppSettingsView(LoginRequiredMixin, StaffRequiredMixin, SettingsTabMixin, UpdateView):
    settings_tab = 'app_settings'
    model = OfficeSettings
    form_class = AppSettingsForm
    template_name = 'settings_app/app_settings.html'
    success_url = reverse_lazy('settings_app:app_settings')

    def get_object(self, queryset=None):
        return OfficeSettings.get_solo()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        import json
        obj = self.get_object()
        raw = obj.office_lawyer_names or '[]'
        try:
            lawyers = json.loads(raw)
        except (json.JSONDecodeError, TypeError):
            lawyers = []
        ctx['office_lawyers_json'] = json.dumps(lawyers, ensure_ascii=False)
        return ctx

    def _save_office_lawyers(self, request):
        """Save office header lawyer names into OfficeSettings.office_lawyer_names (JSON)."""
        import json
        names = request.POST.getlist('lawyer_name')
        result = []
        for name in names:
            name = name.strip()
            if name:
                result.append(name)
        obj = self.get_object()
        obj.office_lawyer_names = json.dumps(result, ensure_ascii=False)
        obj.save(update_fields=['office_lawyer_names'])

    def form_valid(self, form):
        form.save()
        self._save_office_lawyers(self.request)
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': 'تم حفظ إعدادات البرنامج بنجاح'})
        messages.success(self.request, 'تم حفظ إعدادات البرنامج بنجاح')
        return redirect(self.success_url)

    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            errors = {}
            for field, error_list in form.errors.items():
                errors[field] = [str(e) for e in error_list]
            return JsonResponse({'success': False, 'errors': errors}, status=400)
        return super().form_invalid(form)


# ─── Invoice Settings ───

class InvoiceSettingsView(LoginRequiredMixin, StaffRequiredMixin, SettingsTabMixin, UpdateView):
    settings_tab = 'invoice_settings'
    model = OfficeSettings
    form_class = InvoiceSettingsForm
    template_name = 'settings_app/invoice_settings.html'
    success_url = reverse_lazy('settings_app:invoice_settings')

    def get_object(self, queryset=None):
        return OfficeSettings.get_solo()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['templates'] = InvoiceTemplate.objects.all()
        return ctx

    def form_valid(self, form):
        messages.success(self.request, 'تم حفظ إعدادات الفاتورة بنجاح')
        return super().form_valid(form)


# ─── Users & Permissions ───

class UsersSettingsView(LoginRequiredMixin, StaffRequiredMixin, SettingsTabMixin, ListView):
    settings_tab = 'users'
    model = User
    template_name = 'settings_app/users_settings.html'
    context_object_name = 'users'
    paginate_by = 30

    def get_queryset(self):
        return User.objects.all().order_by('-date_joined')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = User.objects.all()
        ctx['active_count'] = qs.filter(is_active=True).count()
        ctx['admin_count'] = qs.filter(is_superuser=True).count()
        return ctx


class UserCreateView(LoginRequiredMixin, SuperuserRequiredMixin, View):
    template_name = 'settings_app/user_create.html'

    def get(self, request):
        form = UserCreateForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = UserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            ActivityLog.objects.create(
                user=request.user, action='create',
                model_name='User', object_repr=str(user),
                details=f'إنشاء مستخدم: {user.username}',
            )
            messages.success(request, f'تم إنشاء المستخدم {user.username} بنجاح')
            return redirect('settings_app:users')
        return render(request, self.template_name, {'form': form})


class UserToggleActiveView(LoginRequiredMixin, SuperuserRequiredMixin, View):
    def post(self, request, user_id):
        target_user = get_object_or_404(User, pk=user_id)
        if target_user == request.user:
            messages.error(request, 'لا يمكنك تعطيل حسابك الخاص')
        else:
            target_user.is_active = not target_user.is_active
            target_user.save(update_fields=['is_active'])
            status_text = 'تفعيل' if target_user.is_active else 'تعطيل'
            ActivityLog.objects.create(
                user=request.user, action='update',
                model_name='User', object_repr=str(target_user),
                details=f'{status_text} المستخدم: {target_user.username}',
            )
            messages.success(request, f'تم {status_text} المستخدم {target_user.username}')
        return redirect('settings_app:users')


class UserDeleteView(LoginRequiredMixin, SuperuserRequiredMixin, View):
    def post(self, request, user_id):
        target_user = get_object_or_404(User, pk=user_id)
        if target_user == request.user:
            messages.error(request, 'لا يمكنك حذف حسابك الخاص')
        elif target_user.is_superuser:
            messages.error(request, 'لا يمكن حذف حساب المدير العام')
        else:
            uname = target_user.username
            ActivityLog.objects.create(
                user=request.user, action='delete',
                model_name='User', object_repr=uname,
                details=f'حذف المستخدم: {uname}',
            )
            target_user.delete()
            messages.success(request, f'تم حذف المستخدم {uname}')
        return redirect('settings_app:users')


class UserPermissionsView(LoginRequiredMixin, SuperuserRequiredMixin, TemplateView):
    template_name = 'settings_app/user_permissions.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from apps.accounts.models import (
            MODULE_CHOICES, PERMISSION_FIELDS, UserModulePermission,
            SETTINGS_TAB_CHOICES, UserSettingsTabPermission,
        )
        target_user = get_object_or_404(User, pk=self.kwargs['user_id'])
        ctx['target_user'] = target_user
        ctx['is_admin_user'] = target_user.is_superuser or target_user.role == 'admin'
        ctx['permission_fields'] = PERMISSION_FIELDS

        existing = {p.module: p for p in UserModulePermission.objects.filter(user=target_user)}
        modules = []
        for code, label in MODULE_CHOICES:
            perm = existing.get(code)
            m_data = {
                'code': code,
                'label': label,
                'allowed': perm.allowed if perm else True,
            }
            for field_name, _ in PERMISSION_FIELDS:
                if perm:
                    m_data[field_name] = getattr(perm, field_name, False)
                else:
                    m_data[field_name] = (field_name == 'can_view')
            modules.append(m_data)
        ctx['modules'] = modules

        existing_tabs = {
            p.tab: p.allowed
            for p in UserSettingsTabPermission.objects.filter(user=target_user)
        }
        settings_tabs = []
        for tab_code, tab_label in SETTINGS_TAB_CHOICES:
            settings_tabs.append({
                'code': tab_code,
                'label': tab_label,
                'allowed': existing_tabs.get(tab_code, True),
            })
        ctx['settings_tabs'] = settings_tabs
        return ctx

    def post(self, request, user_id):
        from apps.accounts.models import (
            MODULE_CHOICES, PERMISSION_FIELDS, UserModulePermission,
            SETTINGS_TAB_CHOICES, UserSettingsTabPermission,
        )
        target_user = get_object_or_404(User, pk=user_id)

        for code, _ in MODULE_CHOICES:
            allowed = request.POST.get(f'{code}_allowed') == 'on'
            defaults = {'allowed': allowed}
            for field_name, _ in PERMISSION_FIELDS:
                action_key = field_name.replace('can_', '')
                val = request.POST.get(f'{code}_{action_key}') == 'on'
                defaults[field_name] = val if allowed else False

            UserModulePermission.objects.update_or_create(
                user=target_user, module=code,
                defaults=defaults,
            )

        for tab_code, _ in SETTINGS_TAB_CHOICES:
            tab_allowed = request.POST.get(f'stab_{tab_code}') == 'on'
            UserSettingsTabPermission.objects.update_or_create(
                user=target_user, tab=tab_code,
                defaults={'allowed': tab_allowed},
            )

        messages.success(request, f'تم تحديث صلاحيات {target_user.get_full_name() or target_user.username}')
        return redirect('settings_app:user_permissions', user_id=user_id)


# ─── Change Password ───

class ChangePasswordView(LoginRequiredMixin, SettingsTabMixin, TemplateView):
    settings_tab = 'change_password'
    template_name = 'settings_app/change_password.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = PasswordChangeForm(self.request.user)
        return ctx

    def post(self, request):
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'تم تغيير كلمة المرور بنجاح')
            return redirect('settings_app:change_password')
        return self.render_to_response(self.get_context_data(form=form))


# ─── Working Hours ───

class WorkingHoursView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = OfficeSettings
    form_class = WorkingHoursForm
    template_name = 'settings_app/working_hours.html'
    success_url = reverse_lazy('settings_app:working_hours')

    def get_object(self, queryset=None):
        return OfficeSettings.get_solo()

    def form_valid(self, form):
        messages.success(self.request, 'تم حفظ ساعات العمل بنجاح')
        return super().form_valid(form)


# ─── Backup (PostgreSQL) ───

def _get_backup_dir():
    backup_dir = os.path.join(django_settings.BASE_DIR, 'backups')
    os.makedirs(backup_dir, exist_ok=True)
    return backup_dir


def _get_db_config():
    db = django_settings.DATABASES.get('default', {})
    return {
        'name': db.get('NAME', ''),
        'user': db.get('USER', ''),
        'password': db.get('PASSWORD', ''),
        'host': db.get('HOST', 'localhost'),
        'port': db.get('PORT', '5432'),
        'engine': db.get('ENGINE', ''),
    }


def _list_backups():
    backup_dir = _get_backup_dir()
    backups = []
    patterns = ['*.sql', '*.sql.gz', '*.dump', '*.dump.gz', '*.json', '*.json.gz', '*.zip']
    for pat in patterns:
        for f in glob.glob(os.path.join(backup_dir, pat)):
            stat = os.stat(f)
            size = stat.st_size
            name = os.path.basename(f)
            is_compressed = name.endswith('.gz') or name.endswith('.zip')

            if name.endswith('.zip'):
                fmt = 'zip'
                has_media = _zip_has_media(f)
            elif '.dump' in name:
                fmt = 'custom'
                has_media = False
            elif '.json' in name:
                fmt = 'json'
                has_media = False
            else:
                fmt = 'sql'
                has_media = False

            backups.append({
                'name': name,
                'path': f,
                'size_bytes': size,
                'size_display': _format_size(size),
                'created_at': datetime.datetime.fromtimestamp(stat.st_mtime),
                'compressed': is_compressed,
                'format': fmt,
                'has_media': has_media,
            })
    backups.sort(key=lambda x: x['created_at'], reverse=True)
    return backups


def _zip_has_media(zip_path):
    """Check if a ZIP backup contains media files."""
    import zipfile
    try:
        with zipfile.ZipFile(zip_path, 'r') as zf:
            return any(n.startswith('media/') for n in zf.namelist())
    except Exception:
        return False


def _format_size(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"


def _get_media_stats():
    """Calculate total media folder size and file count."""
    media_root = str(django_settings.MEDIA_ROOT)
    total_size = 0
    total_count = 0
    if os.path.isdir(media_root):
        for root, _dirs, files in os.walk(media_root):
            for fname in files:
                fpath = os.path.join(root, fname)
                try:
                    total_size += os.path.getsize(fpath)
                    total_count += 1
                except OSError:
                    pass
    return total_size, total_count


def _get_pg_db_size():
    """Get PostgreSQL database size using SQL query."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_database_size(current_database())")
            size_bytes = cursor.fetchone()[0]
            return size_bytes, _format_size(size_bytes)
    except Exception:
        return 0, '0 B'


def _get_pg_stats():
    """Get PostgreSQL performance/health stats."""
    stats = {}
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version()")
            stats['version'] = cursor.fetchone()[0].split(',')[0]

            cursor.execute("SELECT current_database()")
            stats['db_name'] = cursor.fetchone()[0]

            cursor.execute("SELECT pg_database_size(current_database())")
            stats['db_size_bytes'] = cursor.fetchone()[0]
            stats['db_size'] = _format_size(stats['db_size_bytes'])

            cursor.execute("""
                SELECT count(*) FROM pg_stat_activity
                WHERE datname = current_database()
            """)
            stats['active_connections'] = cursor.fetchone()[0]

            cursor.execute("SHOW max_connections")
            stats['max_connections'] = int(cursor.fetchone()[0])

            cursor.execute("""
                SELECT count(*) FROM information_schema.tables
                WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
            """)
            stats['tables_count'] = cursor.fetchone()[0]

            cursor.execute("""
                SELECT schemaname, relname, n_live_tup, n_dead_tup,
                       last_vacuum, last_autovacuum, last_analyze, last_autoanalyze
                FROM pg_stat_user_tables
                ORDER BY n_live_tup DESC LIMIT 10
            """)
            stats['top_tables'] = [
                {
                    'schema': row[0], 'name': row[1],
                    'live_tuples': row[2], 'dead_tuples': row[3],
                    'last_vacuum': row[4], 'last_autovacuum': row[5],
                    'last_analyze': row[6], 'last_autoanalyze': row[7],
                }
                for row in cursor.fetchall()
            ]

            cursor.execute("SHOW shared_buffers")
            stats['shared_buffers'] = cursor.fetchone()[0]

            cursor.execute("SHOW work_mem")
            stats['work_mem'] = cursor.fetchone()[0]

            cursor.execute("SHOW effective_cache_size")
            stats['effective_cache_size'] = cursor.fetchone()[0]

            cursor.execute("SHOW wal_level")
            stats['wal_level'] = cursor.fetchone()[0]

            cursor.execute("SHOW archive_mode")
            stats['archive_mode'] = cursor.fetchone()[0]

            cursor.execute("SHOW ssl")
            stats['ssl_enabled'] = cursor.fetchone()[0] == 'on'

            cursor.execute("SHOW password_encryption")
            stats['password_encryption'] = cursor.fetchone()[0]

            try:
                cursor.execute("SELECT count(*) FROM pg_stat_activity WHERE state = 'idle'")
                stats['idle_connections'] = cursor.fetchone()[0]
            except Exception:
                stats['idle_connections'] = 0

            try:
                cursor.execute("""
                    SELECT sum(xact_commit) as commits, sum(xact_rollback) as rollbacks
                    FROM pg_stat_database WHERE datname = current_database()
                """)
                row = cursor.fetchone()
                stats['total_commits'] = row[0] or 0
                stats['total_rollbacks'] = row[1] or 0
            except Exception:
                stats['total_commits'] = 0
                stats['total_rollbacks'] = 0

            try:
                cursor.execute("""
                    SELECT sum(blks_hit) as hits, sum(blks_read) as reads
                    FROM pg_stat_database WHERE datname = current_database()
                """)
                row = cursor.fetchone()
                hits = row[0] or 0
                reads = row[1] or 0
                stats['cache_hit_ratio'] = round(hits / max(hits + reads, 1) * 100, 1)
            except Exception:
                stats['cache_hit_ratio'] = 0

    except Exception as e:
        stats['error'] = str(e)
    return stats


class BackupView(LoginRequiredMixin, StaffRequiredMixin, SettingsTabMixin, TemplateView):
    settings_tab = 'backup'
    template_name = 'settings_app/backup.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        office = OfficeSettings.get_solo()
        ctx['office'] = office
        ctx['backups'] = _list_backups()
        ctx['pg_stats'] = _get_pg_stats()

        total_backup_size = sum(b['size_bytes'] for b in ctx['backups'])
        ctx['total_backup_size'] = _format_size(total_backup_size)
        ctx['backup_count'] = len(ctx['backups'])

        media_bytes, media_count = _get_media_stats()
        ctx['media_size'] = _format_size(media_bytes)
        ctx['media_files_count'] = media_count

        return ctx


class BackupCreateView(LoginRequiredMixin, StaffRequiredMixin, View):
    """Create a full backup (database + media files) as a ZIP archive."""

    def _try_pgdump(self, db, backup_dir, timestamp, fmt, compress, env):
        """Try pg_dump; returns (db_backup_name, db_backup_path) or raises FileNotFoundError."""
        import subprocess as sp

        if fmt == 'custom':
            ext = '.dump.gz' if compress else '.dump'
        else:
            ext = '.sql.gz' if compress else '.sql'

        db_name = f'database{ext}'
        db_path = os.path.join(backup_dir, db_name)

        if fmt == 'custom':
            cmd = [
                'pg_dump', '-Fc',
                '-h', db['host'], '-p', db['port'],
                '-U', db['user'], '-d', db['name'],
            ]
            if compress:
                cmd.extend(['-Z', '6'])
            cmd.extend(['-f', db_path])
            result = sp.run(cmd, env=env, capture_output=True, text=True, timeout=600)
        else:
            if compress:
                temp_sql = db_path.replace('.gz', '')
                cmd = [
                    'pg_dump',
                    '-h', db['host'], '-p', db['port'],
                    '-U', db['user'], '-d', db['name'],
                    '-f', temp_sql,
                ]
                result = sp.run(cmd, env=env, capture_output=True, text=True, timeout=600)
                if result.returncode == 0:
                    import gzip as gz
                    with open(temp_sql, 'rb') as f_in:
                        with gz.open(db_path, 'wb', compresslevel=6) as f_out:
                            shutil.copyfileobj(f_in, f_out)
                    os.remove(temp_sql)
            else:
                cmd = [
                    'pg_dump',
                    '-h', db['host'], '-p', db['port'],
                    '-U', db['user'], '-d', db['name'],
                    '-f', db_path,
                ]
                result = sp.run(cmd, env=env, capture_output=True, text=True, timeout=600)

        if result.returncode != 0:
            if os.path.exists(db_path):
                os.remove(db_path)
            raise Exception(result.stderr or 'pg_dump failed')

        return db_name, db_path

    def _django_dumpdata(self, backup_dir, timestamp, compress):
        """Fallback: use Django's dumpdata management command to create a JSON backup."""
        from django.core.management import call_command
        from io import StringIO

        ext = '.json.gz' if compress else '.json'
        db_name = f'database{ext}'
        db_path = os.path.join(backup_dir, db_name)

        out = StringIO()
        call_command('dumpdata', '--natural-foreign', '--natural-primary',
                     '--indent', '2', stdout=out, verbosity=0)
        json_data = out.getvalue()

        if compress:
            import gzip as gz
            with gz.open(db_path, 'wt', encoding='utf-8', compresslevel=6) as f:
                f.write(json_data)
        else:
            with open(db_path, 'w', encoding='utf-8') as f:
                f.write(json_data)

        return db_name, db_path

    def _bundle_zip(self, backup_dir, timestamp, db_path, include_media):
        """Bundle the DB dump + media folder into a single ZIP archive."""
        import zipfile
        import json as _json

        zip_name = f'backup_{timestamp}.zip'
        zip_path = os.path.join(backup_dir, zip_name)
        media_root = str(django_settings.MEDIA_ROOT)

        meta = {
            'created_at': timezone.now().isoformat(),
            'db_file': os.path.basename(db_path),
            'has_media': False,
            'media_files_count': 0,
        }

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            zf.write(db_path, f'db/{os.path.basename(db_path)}')

            if include_media and os.path.isdir(media_root):
                count = 0
                for root, _dirs, files in os.walk(media_root):
                    for fname in files:
                        abs_path = os.path.join(root, fname)
                        arc_name = os.path.join('media', os.path.relpath(abs_path, media_root))
                        zf.write(abs_path, arc_name)
                        count += 1
                meta['has_media'] = count > 0
                meta['media_files_count'] = count

            zf.writestr('backup_meta.json', _json.dumps(meta, ensure_ascii=False, indent=2))

        if os.path.exists(db_path):
            os.remove(db_path)

        return zip_name, zip_path, meta

    def post(self, request):
        backup_dir = _get_backup_dir()
        db = _get_db_config()
        office = OfficeSettings.get_solo()

        timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
        fmt = request.POST.get('format', 'sql')
        compress = office.backup_compression
        include_media = request.POST.get('include_media', 'on') == 'on'

        env = os.environ.copy()
        env['PGPASSWORD'] = db['password']

        method_used = 'pg_dump'

        try:
            _db_name, db_path = self._try_pgdump(
                db, backup_dir, timestamp, fmt, compress, env)
        except FileNotFoundError:
            try:
                _db_name, db_path = self._django_dumpdata(
                    backup_dir, timestamp, compress)
                method_used = 'django'
            except Exception as e2:
                msg = f'فشل النسخ الاحتياطي: pg_dump غير متوفر، وفشل البديل أيضاً: {e2}'
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'status': 'error', 'message': msg}, status=500)
                messages.error(request, msg)
                return redirect('settings_app:backup')
        except Exception as e:
            msg = f'خطأ في إنشاء النسخة: {e}'
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': msg}, status=500)
            messages.error(request, msg)
            return redirect('settings_app:backup')

        try:
            backup_name, backup_path, meta = self._bundle_zip(
                backup_dir, timestamp, db_path, include_media)
        except Exception as e:
            if os.path.exists(db_path):
                os.remove(db_path)
            msg = f'خطأ في ضغط النسخة: {e}'
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': msg}, status=500)
            messages.error(request, msg)
            return redirect('settings_app:backup')

        office.last_backup_at = timezone.now()
        office.save(update_fields=['last_backup_at'])

        self._rotate_backups(backup_dir, keep=office.backup_max_count)
        self._cleanup_old_backups(backup_dir, days=office.backup_retention_days)

        method_label = 'Django JSON' if method_used == 'django' else f'PostgreSQL ({fmt})'
        media_info = f' + {meta["media_files_count"]} ملف ميديا' if meta['has_media'] else ''
        ActivityLog.objects.create(
            user=request.user, action='backup',
            model_name='Database', object_repr=backup_name,
            details=f'نسخ احتياطي كامل {method_label}{media_info}: {backup_name}',
        )

        success_msg = f'تم إنشاء النسخة الاحتياطية: {backup_name}'
        if meta['has_media']:
            success_msg += f' (يشمل {meta["media_files_count"]} ملف ميديا)'
        if method_used == 'django':
            success_msg += ' — تم استخدام النسخ البديل Django JSON'

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'message': success_msg,
                'name': backup_name,
                'method': method_used,
                'media_files': meta['media_files_count'],
            })

        messages.success(request, success_msg)
        return redirect('settings_app:backup')

    def _rotate_backups(self, backup_dir, keep=50):
        all_files = []
        for pat in ['*.sql', '*.sql.gz', '*.dump', '*.dump.gz', '*.json', '*.json.gz', '*.zip']:
            all_files.extend(glob.glob(os.path.join(backup_dir, pat)))
        all_files.sort(key=lambda f: os.path.getmtime(f))
        while len(all_files) > keep:
            os.remove(all_files.pop(0))

    def _cleanup_old_backups(self, backup_dir, days=30):
        cutoff = datetime.datetime.now().timestamp() - (days * 86400)
        for pat in ['*.sql', '*.sql.gz', '*.dump', '*.dump.gz', '*.json', '*.json.gz', '*.zip']:
            for f in glob.glob(os.path.join(backup_dir, pat)):
                if os.path.getmtime(f) < cutoff:
                    os.remove(f)


class BackupDownloadView(LoginRequiredMixin, StaffRequiredMixin, View):
    def get(self, request, filename):
        from django.http import FileResponse
        backup_dir = _get_backup_dir()
        filepath = os.path.normpath(os.path.join(backup_dir, filename))
        if not filepath.startswith(os.path.normpath(backup_dir)) or not os.path.exists(filepath):
            messages.error(request, 'الملف غير موجود')
            return redirect('settings_app:backup')

        if filename.endswith('.zip'):
            content_type = 'application/zip'
        elif filename.endswith('.gz'):
            content_type = 'application/gzip'
        elif filename.endswith('.json'):
            content_type = 'application/json'
        else:
            content_type = 'application/sql'
        response = FileResponse(
            open(filepath, 'rb'),
            content_type=content_type,
            as_attachment=True,
            filename=os.path.basename(filepath),
        )
        return response


class BackupDeleteView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, filename):
        backup_dir = _get_backup_dir()
        filepath = os.path.normpath(os.path.join(backup_dir, filename))
        if filepath.startswith(os.path.normpath(backup_dir)) and os.path.exists(filepath):
            os.remove(filepath)
            ActivityLog.objects.create(
                user=request.user, action='delete',
                model_name='Backup', object_repr=filename,
                details=f'حذف نسخة احتياطية: {filename}',
            )
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'status': 'success', 'message': f'تم حذف النسخة: {filename}'})
            messages.success(request, f'تم حذف النسخة: {filename}')
        else:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'الملف غير موجود'}, status=404)
            messages.error(request, 'الملف غير موجود')
        return redirect('settings_app:backup')


class BackupRestoreView(LoginRequiredMixin, SuperuserRequiredMixin, View):
    def _pre_restore_backup(self, backup_dir, db, env):
        """Create a safety backup before restoring. Returns pre_name or None."""
        import subprocess as sp
        import gzip as gz

        pre_ts = timezone.now().strftime('%Y%m%d_%H%M%S')
        try:
            pre_cmd = [
                'pg_dump',
                '-h', db['host'], '-p', db['port'],
                '-U', db['user'], '-d', db['name'],
            ]
            pre_result = sp.run(pre_cmd, env=env, capture_output=True, timeout=600)
            if pre_result.returncode == 0:
                pre_name = f'pre_restore_{pre_ts}.sql.gz'
                pre_path = os.path.join(backup_dir, pre_name)
                with gz.open(pre_path, 'wb') as f:
                    f.write(pre_result.stdout)
                return pre_name
        except FileNotFoundError:
            pass

        try:
            from django.core.management import call_command
            from io import StringIO
            out = StringIO()
            call_command('dumpdata', '--natural-foreign', '--natural-primary',
                         '--indent', '2', stdout=out, verbosity=0)
            pre_name = f'pre_restore_{pre_ts}.json.gz'
            pre_path = os.path.join(backup_dir, pre_name)
            import gzip as gz2
            with gz2.open(pre_path, 'wt', encoding='utf-8', compresslevel=6) as f:
                f.write(out.getvalue())
            return pre_name
        except Exception:
            return None

    def _restore_db_file(self, db_filepath, db, env):
        """Restore a single DB file (sql/dump/json)."""
        import subprocess as sp

        fname = os.path.basename(db_filepath)
        is_json = '.json' in fname
        is_custom = '.dump' in fname
        is_compressed = fname.endswith('.gz')

        if is_json:
            import gzip as gz
            from django.core.management import call_command

            if is_compressed:
                with gz.open(db_filepath, 'rt', encoding='utf-8') as f:
                    json_data = f.read()
            else:
                with open(db_filepath, 'r', encoding='utf-8') as f:
                    json_data = f.read()

            temp_json = db_filepath + '_temp_restore.json'
            with open(temp_json, 'w', encoding='utf-8') as f:
                f.write(json_data)
            try:
                call_command('flush', '--no-input', verbosity=0)
                call_command('loaddata', temp_json, verbosity=0)
            finally:
                if os.path.exists(temp_json):
                    os.remove(temp_json)

        elif is_custom:
            restore_cmd = [
                'pg_restore', '--clean', '--if-exists',
                '-h', db['host'], '-p', db['port'],
                '-U', db['user'], '-d', db['name'],
                db_filepath,
            ]
            sp.run(restore_cmd, env=env, capture_output=True, text=True, timeout=600)

        else:
            import gzip as gz
            if is_compressed:
                with gz.open(db_filepath, 'rb') as f:
                    sql_data = f.read().decode('utf-8')
            else:
                with open(db_filepath, 'r', encoding='utf-8') as f:
                    sql_data = f.read()

            psql_cmd = [
                'psql',
                '-h', db['host'], '-p', db['port'],
                '-U', db['user'], '-d', db['name'],
            ]
            sp.run(psql_cmd, input=sql_data, env=env, capture_output=True, text=True, timeout=600)

    def _restore_zip(self, filepath, db, env, restore_media):
        """Extract a ZIP backup: restore DB + optionally media files."""
        import zipfile
        import tempfile

        media_count = 0
        media_root = str(django_settings.MEDIA_ROOT)

        with zipfile.ZipFile(filepath, 'r') as zf:
            names = zf.namelist()

            db_files = [n for n in names if n.startswith('db/')]
            if not db_files:
                raise Exception('ملف ZIP لا يحتوي على نسخة قاعدة بيانات في مجلد db/')

            with tempfile.TemporaryDirectory() as tmpdir:
                for db_file in db_files:
                    zf.extract(db_file, tmpdir)

                db_extracted = os.path.join(tmpdir, db_files[0])
                self._restore_db_file(db_extracted, db, env)

            if restore_media:
                media_entries = [n for n in names if n.startswith('media/') and not n.endswith('/')]
                for entry in media_entries:
                    rel = os.path.relpath(entry, 'media')
                    dest = os.path.normpath(os.path.join(media_root, rel))
                    if not dest.startswith(os.path.normpath(media_root) + os.sep):
                        logger.warning('Skipping suspicious zip entry: %s', entry)
                        continue
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    with zf.open(entry) as src, open(dest, 'wb') as dst:
                        shutil.copyfileobj(src, dst)
                    media_count += 1

        return media_count

    def post(self, request, filename):
        backup_dir = _get_backup_dir()
        filepath = os.path.normpath(os.path.join(backup_dir, filename))
        db = _get_db_config()

        if not filepath.startswith(os.path.normpath(backup_dir)) or not os.path.exists(filepath):
            messages.error(request, 'الملف غير موجود')
            return redirect('settings_app:backup')

        env = os.environ.copy()
        env['PGPASSWORD'] = db['password']
        restore_media = request.POST.get('restore_media', 'on') == 'on'

        try:
            pre_name = self._pre_restore_backup(backup_dir, db, env)
            is_zip = filename.endswith('.zip')

            if is_zip:
                media_count = self._restore_zip(filepath, db, env, restore_media)
                media_msg = f' + {media_count} ملف ميديا' if media_count else ''
            else:
                self._restore_db_file(filepath, db, env)
                media_msg = ''

            pre_info = f' (نسخة أمان: {pre_name})' if pre_name else ''
            ActivityLog.objects.create(
                user=request.user, action='restore',
                model_name='Database', object_repr=filename,
                details=f'استعادة من نسخة: {filename}{media_msg}{pre_info}',
            )
            messages.success(request, f'تم استعادة النسخة بنجاح: {filename}{media_msg}{pre_info}')

        except FileNotFoundError:
            messages.error(request, 'أدوات pg_restore/psql غير متوفرة. تأكد من تثبيت PostgreSQL Client Tools.')
        except Exception as e:
            messages.error(request, f'خطأ في الاستعادة: {e}')

        return redirect('settings_app:backup')


class BackupUploadView(LoginRequiredMixin, SuperuserRequiredMixin, View):
    """Allow superuser to upload an external backup file for restore."""

    MAX_BACKUP_SIZE = 500 * 1024 * 1024  # 500 MB

    def post(self, request):
        uploaded = request.FILES.get('backup_file')
        if not uploaded:
            messages.error(request, 'لم يتم اختيار ملف')
            return redirect('settings_app:backup')

        if uploaded.size > self.MAX_BACKUP_SIZE:
            messages.error(request, 'حجم الملف يتجاوز الحد المسموح (500 ميجابايت)')
            return redirect('settings_app:backup')

        allowed_ext = ('.sql', '.sql.gz', '.dump', '.dump.gz', '.json', '.json.gz', '.zip')
        name = uploaded.name.lower()
        if not any(name.endswith(ext) for ext in allowed_ext):
            messages.error(request, 'نوع الملف غير مدعوم. الأنواع المسموحة: SQL, Dump, JSON, ZIP (مضغوط أو غير مضغوط)')
            return redirect('settings_app:backup')

        backup_dir = _get_backup_dir()
        safe_name = f'uploaded_{timezone.now().strftime("%Y%m%d_%H%M%S")}_{uploaded.name}'
        safe_name = safe_name.replace(' ', '_').replace('..', '_')
        filepath = os.path.join(backup_dir, safe_name)

        with open(filepath, 'wb') as f:
            for chunk in uploaded.chunks():
                f.write(chunk)

        ActivityLog.objects.create(
            user=request.user, action='backup',
            model_name='Database', object_repr=safe_name,
            details=f'رفع نسخة احتياطية: {safe_name} ({_format_size(os.path.getsize(filepath))})',
        )
        messages.success(request, f'تم رفع النسخة الاحتياطية: {safe_name} — يمكنك الآن استعادتها من القائمة')
        return redirect('settings_app:backup')


class BackupSettingsUpdateView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request):
        office = OfficeSettings.get_solo()
        office.auto_backup_enabled = request.POST.get('auto_backup_enabled') == 'on'
        office.backup_interval_hours = int(request.POST.get('backup_interval_hours', 24))
        office.backup_retention_days = int(request.POST.get('backup_retention_days', 30))
        office.backup_compression = request.POST.get('backup_compression') == 'on'
        office.backup_max_count = int(request.POST.get('backup_max_count', 50))
        office.backup_include_media = request.POST.get('backup_include_media') == 'on'
        office.save(update_fields=[
            'auto_backup_enabled', 'backup_interval_hours', 'backup_retention_days',
            'backup_compression', 'backup_max_count', 'backup_include_media',
        ])
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'success', 'message': 'تم حفظ إعدادات النسخ الاحتياطي'})
        messages.success(request, 'تم حفظ إعدادات النسخ الاحتياطي')
        return redirect('settings_app:backup')


class DatabaseHealthView(LoginRequiredMixin, StaffRequiredMixin, View):
    """API endpoint for live database health stats."""
    def get(self, request):
        stats = _get_pg_stats()
        return JsonResponse(stats)


# ─── WhatsApp Settings ───

class WhatsAppSettingsView(LoginRequiredMixin, StaffRequiredMixin, SettingsTabMixin, UpdateView):
    settings_tab = 'whatsapp'
    model = OfficeSettings
    form_class = WhatsAppSettingsForm
    template_name = 'settings_app/whatsapp_settings.html'
    success_url = reverse_lazy('settings_app:whatsapp')

    def get_object(self, queryset=None):
        return OfficeSettings.get_solo()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from .models import WhatsAppQueue
        ctx['queue_pending'] = WhatsAppQueue.objects.filter(sent=False).count()
        ctx['queue_sent'] = WhatsAppQueue.objects.filter(sent=True).count()
        ctx['queue_recent'] = WhatsAppQueue.objects.order_by('-created_at')[:10]
        return ctx

    def form_valid(self, form):
        form.save()
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': 'تم حفظ إعدادات واتساب بنجاح'})
        messages.success(self.request, 'تم حفظ إعدادات واتساب بنجاح')
        return super().form_valid(form)

    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            errors = {}
            for field, errs in form.errors.items():
                errors[field] = [str(e) for e in errs]
            return JsonResponse({'success': False, 'errors': errors}, status=400)
        messages.error(self.request, 'فشل حفظ الإعدادات — يرجى مراجعة الحقول والمحاولة مرة أخرى')
        return super().form_invalid(form)


class WhatsAppTestView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request):
        phone = request.POST.get('phone', '').strip()
        if not phone:
            return JsonResponse({'success': False, 'message': 'أدخل رقم هاتف للاختبار'})

        from .whatsapp_service import send_whatsapp
        from .models import OfficeSettings, MessageTemplate
        _office_name = OfficeSettings.get_solo().office_name or 'LexOffice Pro'
        test_msg = MessageTemplate.render('whatsapp_test', office_name=_office_name)
        ok, data = send_whatsapp(phone, test_msg)
        if ok:
            return JsonResponse({'success': True, 'message': f'تم إرسال الرسالة بنجاح إلى {phone}'})
        error = data.get('error', str(data))
        return JsonResponse({'success': False, 'message': f'فشل الإرسال: {error}'})


class WhatsAppFlushQueueView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request):
        from .whatsapp_service import flush_offline_queue
        results = flush_offline_queue()
        return JsonResponse({
            'success': True,
            'message': f'تم إعادة إرسال {results["sent"]} رسالة، فشل {results["failed"]}',
            'sent': results['sent'],
            'failed': results['failed'],
        })


# ─── Notifications Settings ───

class NotificationsSettingsView(LoginRequiredMixin, StaffRequiredMixin, SettingsTabMixin, TemplateView):
    settings_tab = 'notifications'
    template_name = 'settings_app/notifications_settings.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from apps.notifications.models import Notification
        today = timezone.now().date()
        ctx['unread_count'] = Notification.objects.filter(
            recipient=self.request.user, read_at__isnull=True
        ).count()
        ctx['today_count'] = Notification.objects.filter(
            recipient=self.request.user, created_at__date=today
        ).count()
        ctx['recent'] = Notification.objects.filter(
            recipient=self.request.user
        ).select_related('template').order_by('-created_at')[:10]
        return ctx


# ─── Activity Log ───

class ActivityLogView(LoginRequiredMixin, StaffRequiredMixin, SettingsTabMixin, ListView):
    settings_tab = 'activity_log'
    model = ActivityLog
    template_name = 'settings_app/activity_log.html'
    context_object_name = 'logs'
    paginate_by = 50

    def get_queryset(self):
        qs = ActivityLog.objects.select_related('user').order_by('-created_at')
        action = self.request.GET.get('action')
        if action:
            qs = qs.filter(action=action)
        return qs


# ─── License ───

class LicenseView(LoginRequiredMixin, StaffRequiredMixin, SettingsTabMixin, TemplateView):
    settings_tab = 'license'
    template_name = 'settings_app/license.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        office = OfficeSettings.get_solo()
        ctx['office'] = office
        days_left = None
        if office.license_expiry_date:
            days_left = (office.license_expiry_date - datetime.date.today()).days
        ctx['days_left'] = days_left
        return ctx

    def post(self, request):
        office = OfficeSettings.get_solo()
        key = request.POST.get('license_key', '').strip()
        if key:
            office.license_key = key
            office.license_status = 'active'
            office.license_expiry_date = datetime.date.today() + datetime.timedelta(days=365)
            office.save()
            messages.success(request, 'تم تفعيل الترخيص بنجاح')
        else:
            messages.error(request, 'يرجى إدخال مفتاح الترخيص')
        return redirect('settings_app:license')


# ─── Dark Mode Toggle ───

class DarkModeToggleView(LoginRequiredMixin, View):
    def post(self, request):
        return JsonResponse({'success': True, 'message': 'يتم التحكم في الوضع الليلي عبر المتصفح'})


# ─── Switch User ───

class SwitchUserView(LoginRequiredMixin, SuperuserRequiredMixin, SettingsTabMixin, TemplateView):
    settings_tab = 'switch_user'
    template_name = 'settings_app/switch_user.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['available_users'] = User.objects.filter(is_active=True).order_by('username')
        return ctx

    def post(self, request):
        from django.contrib.auth import login
        user_id = request.POST.get('user_id')
        if user_id:
            target = get_object_or_404(User, pk=user_id, is_active=True)
            login(request, target, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f'تم التبديل إلى: {target.get_full_name() or target.username}')
            return redirect('dashboard:index')
        messages.error(request, 'يرجى اختيار مستخدم')
        return redirect('settings_app:switch_user')


# ─── Export Data ───

class ExportDataView(LoginRequiredMixin, StaffRequiredMixin, SettingsTabMixin, TemplateView):
    settings_tab = 'export_data'
    template_name = 'settings_app/export_data.html'


class ExportCSVView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request):
        export_type = request.POST.get('type', 'all')
        response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = f'attachment; filename="export_{export_type}_{timezone.now().strftime("%Y%m%d")}.csv"'
        response.write('\ufeff')
        writer = csv.writer(response)

        if export_type in ('clients', 'all'):
            from apps.clients.models import Client
            writer.writerow(['--- العملاء ---'])
            writer.writerow(['الاسم', 'النوع', 'الهاتف', 'البريد', 'تاريخ الإنشاء'])
            for c in Client.objects.all():
                writer.writerow([c.full_name, c.get_client_type_display(), c.phone, c.email, c.created_at])

        if export_type in ('cases', 'all'):
            from apps.cases.models import Case
            writer.writerow([])
            writer.writerow(['--- القضايا ---'])
            writer.writerow(['العنوان', 'رقم القضية', 'الحالة', 'النوع', 'تاريخ الإنشاء'])
            for c in Case.objects.all():
                writer.writerow([c.title, c.case_number, c.get_status_display(), c.get_case_type_display(), c.created_at])

        if export_type in ('invoices', 'all'):
            from apps.invoices.models import Invoice
            writer.writerow([])
            writer.writerow(['--- الفواتير ---'])
            writer.writerow(['رقم الفاتورة', 'العميل', 'المبلغ', 'الحالة', 'التاريخ'])
            for inv in Invoice.objects.select_related('client').all():
                writer.writerow([inv.invoice_number, inv.client, inv.total, inv.get_status_display(), inv.invoice_date])

        ActivityLog.objects.create(
            user=request.user, action='export',
            model_name='Data', object_repr=f'تصدير {export_type}',
            details=f'تصدير البيانات: {export_type}',
        )
        return response


# ─── About ───

class AboutView(LoginRequiredMixin, TemplateView):
    template_name = 'settings_app/about.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['office'] = OfficeSettings.get_solo()
        return ctx


# ─── Factory Reset ───

class FactoryResetView(LoginRequiredMixin, SuperuserRequiredMixin, SettingsTabMixin, TemplateView):
    settings_tab = 'factory_reset'
    template_name = 'settings_app/factory_reset.html'

    def post(self, request):
        confirm_word = request.POST.get('confirm_word', '').strip()
        if confirm_word != 'RESET':
            messages.error(request, 'يجب كتابة كلمة RESET للتأكيد')
            return redirect('settings_app:factory_reset')

        from apps.cases.models import Case
        from apps.clients.models import Client
        from apps.documents.models import Document
        from apps.expenses.models import Expense
        from apps.invoices.models import Invoice
        from apps.notifications.models import Notification
        from apps.payments.models import Payment
        from apps.sessions.models import CourtSession

        deleted = {}
        for model_cls in [Notification, Payment, Invoice, Expense, Document, CourtSession, Case, Client]:
            count = model_cls.objects.count()
            model_cls.objects.all().delete()
            deleted[model_cls.__name__] = count

        ActivityLog.objects.create(
            user=request.user, action='reset',
            model_name='System', object_repr='Factory Reset',
            details=f'إعادة ضبط المصنع. المحذوفات: {deleted}',
        )
        messages.success(request, 'تم إعادة ضبط المصنع بنجاح. تم حذف جميع البيانات التشغيلية.')
        return redirect('settings_app:general')


# ─── Courts List ───

class CourtsListView(LoginRequiredMixin, ListView):
    model = CourtList
    template_name = 'settings_app/courts_list.html'
    context_object_name = 'courts'

    def get_queryset(self):
        return CourtList.objects.filter(is_active=True).order_by('name')


# ─── Legacy redirect ───

class GeneralSettingsView(LoginRequiredMixin, StaffRequiredMixin, TemplateView):
    template_name = 'settings_app/index.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        office = OfficeSettings.get_solo()
        ctx['office'] = office
        ctx['user_count'] = User.objects.filter(is_active=True).count()
        ctx['license_status'] = office.license_status
        days_left = None
        if office.license_expiry_date:
            days_left = (office.license_expiry_date - datetime.date.today()).days
        ctx['license_days_left'] = days_left

        db_path = str(django_settings.DATABASES.get('default', {}).get('NAME', ''))
        db_size = 0
        if db_path and os.path.exists(db_path):
            db_size = os.path.getsize(db_path)
        ctx['db_size_kb'] = round(db_size / 1024, 1) if db_size else 0
        ctx['lawyer_count'] = Lawyer.objects.filter(is_active=True).count()
        ctx['case_category_count'] = CaseCategory.objects.filter(is_active=True).count()
        ctx['court_count'] = CourtList.objects.filter(is_active=True).count()
        ctx['session_type_count'] = SessionType.objects.filter(is_active=True).count()
        ctx['employee_count'] = Employee.objects.count()

        ctx['stab_perms'] = self.request.user.get_settings_tabs_dict()
        return ctx


# ───────────────────────────────────────────────
# إعدادات القضايا والمحامين
# ───────────────────────────────────────────────

class CasesLawyersSettingsView(LoginRequiredMixin, StaffRequiredMixin, SettingsTabMixin, TemplateView):
    settings_tab = 'cases_lawyers'
    template_name = 'settings_app/cases_lawyers.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['lawyers'] = Lawyer.objects.all().order_by('-is_active', 'name')
        ctx['case_categories'] = CaseCategory.objects.all().order_by('-is_active', 'name')
        ctx['courts'] = CourtList.objects.all().order_by('-is_active', 'name')
        ctx['session_types'] = SessionType.objects.all().order_by('-is_active', 'name')
        ctx['lawyer_form'] = LawyerForm()
        ctx['category_form'] = CaseCategoryForm()
        ctx['court_form'] = CourtListForm()
        ctx['session_type_form'] = SessionTypeForm()
        return ctx


class LawyerCreateView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request):
        form = LawyerForm(request.POST)
        if form.is_valid():
            lawyer = form.save()
            ActivityLog.objects.create(
                user=request.user, action='create',
                model_name='Lawyer', object_repr=lawyer.name,
                details=f'إضافة محامي: {lawyer.name}',
            )
            messages.success(request, f'تم إضافة المحامي: {lawyer.name}')
        else:
            messages.error(request, 'خطأ في البيانات، يرجى المحاولة مرة أخرى')
        return redirect('settings_app:cases_lawyers')


class LawyerToggleView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        lawyer = get_object_or_404(Lawyer, pk=pk)
        lawyer.is_active = not lawyer.is_active
        lawyer.save(update_fields=['is_active'])
        status_text = 'تفعيل' if lawyer.is_active else 'تعطيل'
        messages.success(request, f'تم {status_text} المحامي: {lawyer.name}')
        return redirect('settings_app:cases_lawyers')


class LawyerDeleteView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        lawyer = get_object_or_404(Lawyer, pk=pk)
        name = lawyer.name
        lawyer.delete()
        ActivityLog.objects.create(
            user=request.user, action='delete',
            model_name='Lawyer', object_repr=name,
            details=f'حذف محامي: {name}',
        )
        messages.success(request, f'تم حذف المحامي: {name}')
        return redirect('settings_app:cases_lawyers')


class CaseCategoryCreateView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request):
        form = CaseCategoryForm(request.POST)
        if form.is_valid():
            cat = form.save()
            ActivityLog.objects.create(
                user=request.user, action='create',
                model_name='CaseCategory', object_repr=cat.name,
                details=f'إضافة نوع قضية: {cat.name}',
            )
            messages.success(request, f'تم إضافة نوع القضية: {cat.name}')
        else:
            messages.error(request, 'خطأ في البيانات، يرجى المحاولة مرة أخرى')
        return redirect('settings_app:cases_lawyers')


class CaseCategoryToggleView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        cat = get_object_or_404(CaseCategory, pk=pk)
        cat.is_active = not cat.is_active
        cat.save(update_fields=['is_active'])
        status_text = 'تفعيل' if cat.is_active else 'تعطيل'
        messages.success(request, f'تم {status_text} نوع القضية: {cat.name}')
        return redirect('settings_app:cases_lawyers')


class CaseCategoryDeleteView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        cat = get_object_or_404(CaseCategory, pk=pk)
        name = cat.name
        cat.delete()
        messages.success(request, f'تم حذف نوع القضية: {name}')
        return redirect('settings_app:cases_lawyers')


class CourtCreateView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request):
        form = CourtListForm(request.POST)
        if form.is_valid():
            court = form.save()
            ActivityLog.objects.create(
                user=request.user, action='create',
                model_name='CourtList', object_repr=court.name,
                details=f'إضافة محكمة: {court.name}',
            )
            messages.success(request, f'تم إضافة المحكمة: {court.name}')
        else:
            messages.error(request, 'خطأ في البيانات، يرجى المحاولة مرة أخرى')
        return redirect('settings_app:cases_lawyers')


class CourtToggleView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        court = get_object_or_404(CourtList, pk=pk)
        court.is_active = not court.is_active
        court.save(update_fields=['is_active'])
        status_text = 'تفعيل' if court.is_active else 'تعطيل'
        messages.success(request, f'تم {status_text} المحكمة: {court.name}')
        return redirect('settings_app:cases_lawyers')


class CourtDeleteView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        court = get_object_or_404(CourtList, pk=pk)
        name = court.name
        court.delete()
        messages.success(request, f'تم حذف المحكمة: {name}')
        return redirect('settings_app:cases_lawyers')


# ── أنواع الجلسات ──

class SessionTypeCreateView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request):
        form = SessionTypeForm(request.POST)
        if form.is_valid():
            st = form.save()
            ActivityLog.objects.create(
                user=request.user, action='create',
                model_name='SessionType', object_repr=st.name,
                details=f'إضافة نوع جلسة: {st.name}',
            )
            messages.success(request, f'تم إضافة نوع الجلسة: {st.name}')
        else:
            messages.error(request, 'خطأ في البيانات، يرجى المحاولة مرة أخرى')
        return redirect('settings_app:cases_lawyers')


class SessionTypeToggleView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        st = get_object_or_404(SessionType, pk=pk)
        st.is_active = not st.is_active
        st.save(update_fields=['is_active'])
        status = 'تفعيل' if st.is_active else 'تعطيل'
        messages.success(request, f'تم {status} نوع الجلسة: {st.name}')
        return redirect('settings_app:cases_lawyers')


class SessionTypeDeleteView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        st = get_object_or_404(SessionType, pk=pk)
        name = st.name
        st.delete()
        messages.success(request, f'تم حذف نوع الجلسة: {name}')
        return redirect('settings_app:cases_lawyers')


class LawyerEditView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        lawyer = get_object_or_404(Lawyer, pk=pk)
        form = LawyerForm(request.POST, instance=lawyer)
        if form.is_valid():
            form.save()
            ActivityLog.objects.create(
                user=request.user, action='update',
                model_name='Lawyer', object_repr=lawyer.name,
                details=f'تعديل محامي: {lawyer.name}',
            )
            messages.success(request, f'تم تعديل المحامي: {lawyer.name}')
        else:
            messages.error(request, 'خطأ في البيانات، يرجى المحاولة مرة أخرى')
        return redirect('settings_app:cases_lawyers')


class CaseCategoryEditView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        cat = get_object_or_404(CaseCategory, pk=pk)
        form = CaseCategoryForm(request.POST, instance=cat)
        if form.is_valid():
            form.save()
            ActivityLog.objects.create(
                user=request.user, action='update',
                model_name='CaseCategory', object_repr=cat.name,
                details=f'تعديل نوع قضية: {cat.name}',
            )
            messages.success(request, f'تم تعديل نوع القضية: {cat.name}')
        else:
            messages.error(request, 'خطأ في البيانات، يرجى المحاولة مرة أخرى')
        return redirect('settings_app:cases_lawyers')


class CourtEditView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        court = get_object_or_404(CourtList, pk=pk)
        form = CourtListForm(request.POST, instance=court)
        if form.is_valid():
            form.save()
            ActivityLog.objects.create(
                user=request.user, action='update',
                model_name='CourtList', object_repr=court.name,
                details=f'تعديل محكمة: {court.name}',
            )
            messages.success(request, f'تم تعديل المحكمة: {court.name}')
        else:
            messages.error(request, 'خطأ في البيانات، يرجى المحاولة مرة أخرى')
        return redirect('settings_app:cases_lawyers')


class SessionTypeEditView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        st = get_object_or_404(SessionType, pk=pk)
        form = SessionTypeForm(request.POST, instance=st)
        if form.is_valid():
            form.save()
            ActivityLog.objects.create(
                user=request.user, action='update',
                model_name='SessionType', object_repr=st.name,
                details=f'تعديل نوع جلسة: {st.name}',
            )
            messages.success(request, f'تم تعديل نوع الجلسة: {st.name}')
        else:
            messages.error(request, 'خطأ في البيانات، يرجى المحاولة مرة أخرى')
        return redirect('settings_app:cases_lawyers')


# ═══════════════════════════════════════════════════════════════
#  الموظفون
# ═══════════════════════════════════════════════════════════════

class EmployeesListView(LoginRequiredMixin, StaffRequiredMixin, View):
    def get(self, request):
        employees = Employee.objects.all()
        form = EmployeeForm()
        settings_obj = OfficeSettings.objects.first()
        return render(request, 'settings_app/employees.html', {
            'employees': employees,
            'form': form,
            'office_name': settings_obj.office_name if settings_obj else 'LexOffice Pro',
            'active_count': employees.filter(is_active=True).count(),
            'inactive_count': employees.filter(is_active=False).count(),
            'total_count': employees.count(),
        })


class EmployeeCreateView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request):
        form = EmployeeForm(request.POST)
        if form.is_valid():
            emp = form.save()
            ActivityLog.objects.create(
                user=request.user, action='create',
                model_name='Employee', object_repr=emp.name,
                details=f'إضافة موظف: {emp.name}',
            )
            messages.success(request, f'تم إضافة الموظف: {emp.name}')
        else:
            messages.error(request, 'خطأ في البيانات، يرجى المحاولة مرة أخرى')
        return redirect('settings_app:employees')


class EmployeeEditView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        emp = get_object_or_404(Employee, pk=pk)
        form = EmployeeForm(request.POST, instance=emp)
        if form.is_valid():
            form.save()
            messages.success(request, f'تم تعديل بيانات الموظف: {emp.name}')
        else:
            messages.error(request, 'خطأ في البيانات، يرجى المحاولة مرة أخرى')
        return redirect('settings_app:employees')


class EmployeeToggleView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        emp = get_object_or_404(Employee, pk=pk)
        emp.is_active = not emp.is_active
        emp.save(update_fields=['is_active'])
        status = 'تفعيل' if emp.is_active else 'تعطيل'
        messages.success(request, f'تم {status} الموظف: {emp.name}')
        return redirect('settings_app:employees')


class EmployeeDeleteView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        emp = get_object_or_404(Employee, pk=pk)
        name = emp.name
        emp.delete()
        ActivityLog.objects.create(
            user=request.user, action='delete',
            model_name='Employee', object_repr=name,
            details=f'حذف موظف: {name}',
        )
        messages.success(request, f'تم حذف الموظف: {name}')
        return redirect('settings_app:employees')


# ─── Message Templates ───

class MessageTemplatesView(LoginRequiredMixin, StaffRequiredMixin, SettingsTabMixin, TemplateView):
    settings_tab = 'message_templates'
    template_name = 'settings_app/message_templates.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['templates'] = MessageTemplate.objects.all().order_by('key')
        ctx['variable_descriptions'] = VARIABLE_DESCRIPTIONS
        ctx['defaults'] = MESSAGE_TEMPLATE_DEFAULTS
        return ctx


class MessageTemplateUpdateView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        tpl = get_object_or_404(MessageTemplate, pk=pk)
        new_body = request.POST.get('body', '').strip()
        if new_body:
            tpl.body = new_body
            tpl.save(update_fields=['body', 'updated_at'])
            ActivityLog.objects.create(
                user=request.user, action='edit',
                model_name='MessageTemplate', object_repr=tpl.label,
                details=f'تعديل قالب رسالة: {tpl.label}',
            )
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'ok': True, 'message': f'تم حفظ قالب "{tpl.label}" بنجاح'})
        messages.success(request, f'تم حفظ قالب "{tpl.label}" بنجاح')
        return redirect('settings_app:message_templates')


class MessageTemplateResetView(LoginRequiredMixin, StaffRequiredMixin, View):
    def post(self, request, pk):
        tpl = get_object_or_404(MessageTemplate, pk=pk)
        default_body = MESSAGE_TEMPLATE_DEFAULTS.get(tpl.key, '')
        if default_body:
            tpl.body = default_body
            tpl.save(update_fields=['body', 'updated_at'])
            ActivityLog.objects.create(
                user=request.user, action='edit',
                model_name='MessageTemplate', object_repr=tpl.label,
                details=f'إعادة تعيين قالب رسالة: {tpl.label} إلى النص الافتراضي',
            )
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'ok': True, 'body': tpl.body, 'message': f'تم إعادة تعيين "{tpl.label}" إلى النص الافتراضي'})
        messages.success(request, f'تم إعادة تعيين "{tpl.label}" إلى النص الافتراضي')
        return redirect('settings_app:message_templates')
