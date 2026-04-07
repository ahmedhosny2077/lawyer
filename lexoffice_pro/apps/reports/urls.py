from django.urls import path

from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.ReportsIndexView.as_view(), name='index'),
    path('financial/', views.FinancialReportView.as_view(), name='financial'),
    path('financial/export/pdf/', views.FinancialExportPDFView.as_view(), name='financial_export_pdf'),
    path('financial/export/excel/', views.FinancialExportExcelView.as_view(), name='financial_export_excel'),
    path('cases/', views.CasesReportView.as_view(), name='cases'),
    path('sessions/', views.SessionsReportView.as_view(), name='sessions'),
    path('clients/', views.ClientsReportView.as_view(), name='clients'),
    path('custom/', views.CustomReportView.as_view(), name='custom'),
]
