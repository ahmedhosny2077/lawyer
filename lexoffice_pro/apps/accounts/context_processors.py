def user_permissions(request):
    """Inject user module permissions dict into every template."""
    user = request.user
    if not user.is_authenticated:
        return {'user_perms': {}}

    try:
        perms = user.get_permissions_dict()
    except Exception:
        perms = {}
    return {'user_perms': perms}
