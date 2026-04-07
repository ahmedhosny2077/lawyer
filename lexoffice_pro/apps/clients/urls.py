from django.urls import path

from . import views

app_name = 'clients'

urlpatterns = [
    path('', views.ClientListView.as_view(), name='list'),
    path('debtors/', views.DebtorsListView.as_view(), name='debtors'),
    path('debtors/<uuid:pk>/remind/', views.SendDebtReminderView.as_view(), name='send_debt_reminder'),
    path('search-by-phone/', views.ClientSearchByPhoneView.as_view(), name='search_by_phone'),
    path('create/', views.ClientCreateView.as_view(), name='create'),
    path('<uuid:pk>/', views.ClientDetailView.as_view(), name='detail'),
    path('<uuid:pk>/update/', views.ClientUpdateView.as_view(), name='update'),
    path('<uuid:pk>/delete/', views.ClientDeleteView.as_view(), name='delete'),
    path('<uuid:pk>/statement/', views.ClientStatementView.as_view(), name='statement'),
    path('<uuid:pk>/statement/whatsapp/', views.SendStatementWhatsAppView.as_view(), name='send_statement_whatsapp'),
    path('<uuid:pk>/statement/pdf/', views.DownloadStatementPDFView.as_view(), name='download_statement_pdf'),
]
