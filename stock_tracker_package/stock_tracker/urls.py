from django.urls import path, include
from django.contrib import admin
from rest_framework.routers import DefaultRouter
from stocks.views import StockViewSet, ExchangeViewSet, SectorViewSet, StockNewsViewSet
from market.views import MarketIndexViewSet
from watchlist.views import WatchlistViewSet, StockAlertViewSet
from accounts.views import UserViewSet, UserPreferenceViewSet

# Create a router and register our viewsets with it
router = DefaultRouter()
router.register(r'stocks', StockViewSet)
router.register(r'exchanges', ExchangeViewSet)
router.register(r'sectors', SectorViewSet)
router.register(r'news', StockNewsViewSet)
router.register(r'indices', MarketIndexViewSet)
router.register(r'watchlists', WatchlistViewSet, basename='watchlist')
router.register(r'alerts', StockAlertViewSet, basename='alert')
router.register(r'users', UserViewSet, basename='user')
router.register(r'preferences', UserPreferenceViewSet, basename='preference')

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API URLs
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
    
    # App URLs
    path('', include('stocks.urls')),
    path('market/', include('market.urls')),
    path('watchlist/', include('watchlist.urls')),
    path('accounts/', include('accounts.urls')),
]
