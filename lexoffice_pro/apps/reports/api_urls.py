from django.urls import path

from . import views

urlpatterns = [
    path('financial/', views.FinancialReportAPIView.as_view(), name='api_financial'),
    path('cases/', views.CasesReportAPIView.as_view(), name='api_cases'),
    path('sessions/', views.SessionsReportAPIView.as_view(), name='api_sessions'),
    path('clients/', views.ClientsReportAPIView.as_view(), name='api_clients'),
    path('performance/', views.PerformanceReportAPIView.as_view(), name='api_performance'),
    path('custom/', views.CustomReportAPIView.as_view(), name='api_custom'),
]
