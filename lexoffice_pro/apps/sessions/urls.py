from django.urls import path

from . import views

app_name = 'sessions'

urlpatterns = [
    path('', views.SessionListView.as_view(), name='list'),
    path('today/', views.TodaySessionsView.as_view(), name='today'),
    path('create/', views.SessionCreateView.as_view(), name='create'),
    path('quick-add/', views.SessionQuickAddView.as_view(), name='quick_add'),
    path('client-cases/', views.ClientCasesForSessionView.as_view(), name='client_cases'),
    path('<uuid:pk>/', views.SessionDetailView.as_view(), name='detail'),
    path('<uuid:pk>/edit/', views.SessionUpdateView.as_view(), name='update'),
    path('<uuid:pk>/postpone/', views.SessionPostponeView.as_view(), name='postpone'),
]
