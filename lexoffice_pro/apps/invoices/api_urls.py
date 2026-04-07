from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views_api

router = DefaultRouter()
router.register(r'', views_api.InvoiceViewSet, basename='api-invoice')

urlpatterns = [
    path('', include(router.urls)),
]
