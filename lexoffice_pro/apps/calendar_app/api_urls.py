from django.urls import path

from .views_api import FullCalendarEventsAPIView

urlpatterns = [
    path('events/', FullCalendarEventsAPIView.as_view(), name='fc_events'),
]
