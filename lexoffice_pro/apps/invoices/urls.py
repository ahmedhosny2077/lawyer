from django.urls import path

from . import views

app_name = 'invoices'

urlpatterns = [
    path('', views.InvoiceListView.as_view(), name='list'),
    path('new/', views.InvoiceCreateView.as_view(), name='create'),
    path('<uuid:pk>/', views.InvoiceDetailView.as_view(), name='detail'),
    path('<uuid:pk>/edit/', views.InvoiceUpdateView.as_view(), name='update'),
    path('<uuid:pk>/delete/', views.InvoiceDeleteView.as_view(), name='delete'),
]
