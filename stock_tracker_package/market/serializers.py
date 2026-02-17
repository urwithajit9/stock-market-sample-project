from rest_framework import serializers
from .models import MarketIndex, IndexPrice

class IndexPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = IndexPrice
        fields = ['id', 'timestamp', 'open', 'high', 'low', 'close', 'volume', 'change', 'change_percent']

class MarketIndexListSerializer(serializers.ModelSerializer):
    latest_price = serializers.SerializerMethodField()
    
    class Meta:
        model = MarketIndex
        fields = ['id', 'name', 'symbol', 'exchange', 'is_active', 'latest_price']
    
    def get_latest_price(self, obj):
        latest_price = obj.prices.order_by('-timestamp').first()
        if latest_price:
            return {
                'close': latest_price.close,
                'change': latest_price.change,
                'change_percent': latest_price.change_percent,
                'timestamp': latest_price.timestamp
            }
        return None

class MarketIndexDetailSerializer(serializers.ModelSerializer):
    latest_price = serializers.SerializerMethodField()
    historical_prices = serializers.SerializerMethodField()
    
    class Meta:
        model = MarketIndex
        fields = ['id', 'name', 'symbol', 'exchange', 'description', 'is_active', 'latest_price', 'historical_prices']
    
    def get_latest_price(self, obj):
        latest_price = obj.prices.order_by('-timestamp').first()
        if latest_price:
            return {
                'open': latest_price.open,
                'high': latest_price.high,
                'low': latest_price.low,
                'close': latest_price.close,
                'volume': latest_price.volume,
                'change': latest_price.change,
                'change_percent': latest_price.change_percent,
                'timestamp': latest_price.timestamp
            }
        return None
    
    def get_historical_prices(self, obj):
        # Get last 30 days of prices
        prices = obj.prices.order_by('-timestamp')[:30]
        return IndexPriceSerializer(prices, many=True).data
