from rest_framework.routers import DefaultRouter

from .views import ClientContactViewSet, ClientViewSet

app_name = 'clients_api'

router = DefaultRouter()
router.register(r'', ClientViewSet, basename='client')
router.register(r'contacts', ClientContactViewSet, basename='client-contact')

urlpatterns = router.urls
