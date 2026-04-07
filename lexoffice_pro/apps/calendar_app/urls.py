from django.urls import path

from . import views

app_name = 'calendar_app'

urlpatterns = [
    path('', views.CalendarView.as_view(), name='calendar'),
    path('events/create/', views.EventCreateView.as_view(), name='event_create'),
    path('events/<uuid:pk>/edit/', views.EventUpdateView.as_view(), name='event_update'),
]
