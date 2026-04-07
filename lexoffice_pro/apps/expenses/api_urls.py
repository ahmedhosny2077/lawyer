from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views_api

router = DefaultRouter()
router.register(r'categories', views_api.ExpenseCategoryViewSet, basename='api-expense-category')
router.register(r'', views_api.ExpenseViewSet, basename='api-expense')

urlpatterns = [
    path('', include(router.urls)),
]
