from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views_api import CourtSessionViewSet

router = DefaultRouter()
router.register('', CourtSessionViewSet, basename='courtsession')

urlpatterns = [
    path('', include(router.urls)),
]
