from django.urls import path

from . import views

urlpatterns = [
    path('list/', views.NotificationListAPIView.as_view(), name='api_notification_list'),
    path('mark-read/', views.mark_read_api_view, name='api_notification_mark_read'),
    path('preferences/', views.notification_preferences_api_view, name='api_notification_preferences'),
]
