from rest_framework.routers import DefaultRouter
from .views import TrendViewSet

router = DefaultRouter()
router.register(r'trends', TrendViewSet, basename='trends')

urlpatterns = router.urls
