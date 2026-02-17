from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # Stock-specific updates
    re_path(r'ws/stocks/(?P<symbol>[^/]+)/(?P<exchange>[^/]+)/$', 
            consumers.StockConsumer.as_asgi()),
    
    # Exchange-wide updates
    re_path(r'ws/exchange/(?P<exchange>[^/]+)/$', 
            consumers.StockConsumer.as_asgi()),
    
    # Watchlist updates
    re_path(r'ws/watchlist/(?P<watchlist_id>\d+)/$', 
            consumers.StockConsumer.as_asgi()),
    
    # Market-wide updates (indices)
    re_path(r'ws/market/$', 
            consumers.StockConsumer.as_asgi()),
]
