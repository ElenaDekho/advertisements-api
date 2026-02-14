from rest_framework.routers import DefaultRouter
from advertisements.views import AdvertisementViewSet
from advertisements.favorites_views import FavoriteViewSet

router = DefaultRouter()
router.register('advertisements', AdvertisementViewSet, basename='advertisement')
router.register('favorites', FavoriteViewSet, basename='favorites')

urlpatterns = router.urls