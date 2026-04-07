from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('django-admin/', admin.site.urls),

    path('', include('apps.dashboard.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path('clients/', include('apps.clients.urls')),
    path('cases/', include('apps.cases.urls')),
    path('calendar/', include('apps.calendar_app.urls')),
    path('sessions/', include('apps.sessions.urls')),
    path('documents/', include('apps.documents.urls')),
    path('invoices/', include('apps.invoices.urls')),
    path('payments/', include('apps.payments.urls')),
    path('expenses/', include('apps.expenses.urls')),
    path('reports/', include('apps.reports.urls')),
    path('notifications/', include('apps.notifications.urls')),
    path('settings/', include('apps.settings_app.urls')),

    path('api/', include([
        path('clients/', include('apps.clients.api_urls')),
        path('cases/', include('apps.cases.api_urls')),
        path('sessions/', include('apps.sessions.api_urls')),
        path('documents/', include('apps.documents.api_urls')),
        path('invoices/', include('apps.invoices.api_urls')),
        path('payments/', include('apps.payments.api_urls')),
        path('notifications/', include('apps.notifications.api_urls')),
        path('calendar/', include('apps.calendar_app.api_urls')),
        path('reports/', include('apps.reports.api_urls')),
        path('expenses/', include('apps.expenses.api_urls')),
    ])),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
