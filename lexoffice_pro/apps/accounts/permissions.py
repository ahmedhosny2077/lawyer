from rest_framework.permissions import BasePermission

from .mixins import MODULE_MAP

ACTION_TO_PERM = {
    'list': 'view',
    'retrieve': 'view',
    'create': 'create',
    'update': 'edit',
    'partial_update': 'edit',
    'destroy': 'delete',
}


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'admin'


class IsLawyer(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ('admin', 'lawyer')


class IsAccountant(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ('admin', 'accountant')


class IsStaff(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in (
            'admin', 'lawyer', 'assistant', 'accountant'
        )


class ModulePermission(BasePermission):
    """
    DRF permission that enforces the same module/action permissions
    used by the HTML views via ModulePermissionMixin.

    Set `module_code` on the ViewSet (e.g. module_code = 'cases').
    If not set, it tries to detect from the URL namespace.
    """

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser or getattr(user, 'role', '') == 'admin':
            return True

        module = getattr(view, 'module_code', None)
        if not module:
            match = request.resolver_match
            if match and match.app_name:
                module = MODULE_MAP.get(match.app_name)
        if not module:
            return False

        if not user.has_module_perm(module):
            return False

        action = getattr(view, 'action', None)
        perm_action = ACTION_TO_PERM.get(action)
        if perm_action and not user.has_action_perm(module, perm_action):
            return False

        return True
