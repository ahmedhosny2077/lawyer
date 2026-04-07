from django.apps import AppConfig


class SessionsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.sessions'
    label = 'court_sessions'
    verbose_name = 'جلسات المحكمة'

    def ready(self):
        import apps.sessions.signals  # noqa: F401
