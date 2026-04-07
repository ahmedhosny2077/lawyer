from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views_api import CaseUpdateViewSet, CaseViewSet

router = DefaultRouter()
# Register specific paths before the catch-all list/detail at '' so «updates» is not parsed as a UUID pk.
router.register('updates', CaseUpdateViewSet, basename='case-update')
router.register('', CaseViewSet, basename='case')

urlpatterns = [
    path('', include(router.urls)),
]
