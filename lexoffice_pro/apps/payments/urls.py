from django.urls import path

from . import views

app_name = 'payments'

urlpatterns = [
    path('', views.PaymentListView.as_view(), name='list'),
    path('new/', views.PaymentCreateView.as_view(), name='create'),
    path('client-cases/', views.ClientCasesAPIView.as_view(), name='client_cases'),
    path('<uuid:pk>/', views.PaymentDetailView.as_view(), name='detail'),
    path('<uuid:pk>/delete/', views.PaymentDeleteView.as_view(), name='delete'),
]
