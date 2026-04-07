from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def has_perm(context, module_code, action=None):
    """
    Usage in templates:
      {% load perm_tags %}
      {% has_perm 'clients' as can_clients %}
      {% if can_clients %}...{% endif %}

      {% has_perm 'clients' 'create' as can_create_client %}
      {% if can_create_client %}...{% endif %}
    """
    user = context.get('user') or context['request'].user
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser or getattr(user, 'role', '') == 'admin':
        return True
    if action:
        return user.has_action_perm(module_code, action)
    return user.has_module_perm(module_code)


@register.filter
def module_allowed(user_perms, module_code):
    """
    Usage: {% if user_perms|module_allowed:'clients' %}
    """
    if not user_perms:
        return False
    perm = user_perms.get(module_code, {})
    return perm.get('allowed', False)


@register.filter
def module_action(user_perms, key):
    """
    Usage: {% if user_perms|module_action:'clients.create' %}
    key format: 'module.action'
    """
    if not user_perms:
        return False
    parts = key.split('.', 1)
    if len(parts) != 2:
        return False
    module_code, action = parts
    perm = user_perms.get(module_code, {})
    if not perm.get('allowed', False):
        return False
    return perm.get(f'can_{action}', False)
