from django.contrib.auth.mixins import AccessMixin
from django.core.exceptions import PermissionDenied

MODULE_MAP = {
    'dashboard': 'dashboard',
    'clients': 'clients',
    'cases': 'cases',
    'sessions': 'sessions',
    'calendar_app': 'calendar',
    'documents': 'documents',
    'invoices': 'invoices',
    'payments': 'payments',
    'expenses': 'expenses',
    'reports': 'reports',
    'notifications': 'notifications',
    'settings_app': 'settings',
}

ACTION_MAP = {
    'list': 'view',
    'detail': 'view',
    'create': 'create',
    'update': 'edit',
    'edit': 'edit',
    'delete': 'delete',
    'export': 'export',
    'export_data': 'export',
    'export_csv': 'export',
    'export_pdf': 'export',
    'import': 'import',
    'import_data': 'import',
    'import_csv': 'import',
    'print': 'print',
    'send_whatsapp': 'send_whatsapp',
    'send_email': 'send_email',
    'change_status': 'change_status',
    'toggle_status': 'change_status',
    'manage_attachments': 'manage_attachments',
    'upload': 'manage_attachments',
    'view_financial': 'view_financial',
    'financial': 'view_financial',
    'statement': 'view_financial',
    'assign': 'assign',
    'approve': 'approve',
    'bulk_action': 'bulk_action',
    'bulk_delete': 'bulk_action',
    'bulk_update': 'bulk_action',
}


class ModulePermissionMixin(AccessMixin):
    """
    Add to any CBV alongside LoginRequiredMixin.
    Set `module_code` on the view, or it's auto-detected from URL namespace.
    Optionally set `required_action`.
    """
    module_code = None
    required_action = None
    raise_exception = True

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        user = request.user
        if user.is_superuser or getattr(user, 'role', '') == 'admin':
            return super().dispatch(request, *args, **kwargs)

        module = self._resolve_module()
        if module:
            if not user.has_module_perm(module):
                raise PermissionDenied
            action = self._resolve_action()
            if action and not user.has_action_perm(module, action):
                raise PermissionDenied

        return super().dispatch(request, *args, **kwargs)

    def _resolve_module(self):
        if self.module_code:
            return self.module_code
        match = self.request.resolver_match
        if match and match.app_name:
            return MODULE_MAP.get(match.app_name)
        return None

    def _resolve_action(self):
        if self.required_action:
            return self.required_action
        match = self.request.resolver_match
        if match and match.url_name:
            return ACTION_MAP.get(match.url_name)
        return None


def check_module_permission(request, module_code, action=None):
    """Functional helper for FBVs."""
    user = request.user
    if not user.is_authenticated:
        return False
    if user.is_superuser or getattr(user, 'role', '') == 'admin':
        return True
    if not user.has_module_perm(module_code):
        return False
    if action:
        return user.has_action_perm(module_code, action)
    return True
