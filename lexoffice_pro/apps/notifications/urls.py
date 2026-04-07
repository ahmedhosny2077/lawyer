from django.urls import path

from . import views

app_name = 'notifications'

urlpatterns = [
    # Template views (HTML pages)
    path('', views.NotificationListPageView.as_view(), name='list'),
    path('mark-read/', views.MarkReadView.as_view(), name='mark_read'),
    path('preferences/', views.NotificationPreferencesPageView.as_view(), name='preferences'),
]
