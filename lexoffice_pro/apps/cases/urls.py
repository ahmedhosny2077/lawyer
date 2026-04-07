from django.urls import path

from . import views

app_name = 'cases'

urlpatterns = [
    path('', views.CaseListView.as_view(), name='list'),
    path('create/', views.CaseCreateView.as_view(), name='create'),
    path('<uuid:pk>/', views.CaseDetailView.as_view(), name='detail'),
    path('<uuid:pk>/edit/', views.CaseUpdateView.as_view(), name='update'),
    path('<uuid:pk>/delete/', views.CaseDeleteView.as_view(), name='delete'),
    path('<uuid:pk>/transfer/', views.CaseTransferView.as_view(), name='transfer'),
    path('<uuid:pk>/close/', views.CaseCloseView.as_view(), name='close'),
    path('<uuid:pk>/reopen/', views.CaseReopenView.as_view(), name='reopen'),
]
