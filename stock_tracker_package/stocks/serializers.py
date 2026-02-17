from rest_framework import serializers
from .models import Stock, StockPrice, Exchange, Sector, StockNews

class ExchangeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exchange
        fields = ['code', 'name', 'country', 'timezone', 'opening_time', 'closing_time', 'website', 'is_active']

class SectorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sector
        fields = ['id', 'name', 'description']

class StockPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockPrice
        fields = ['id', 'timestamp', 'open', 'high', 'low', 'close', 'volume', 'change', 'change_percent']

class StockNewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockNews
        fields = ['id', 'title', 'content', 'source', 'url', 'published_at']

class StockListSerializer(serializers.ModelSerializer):
    exchange = ExchangeSerializer(read_only=True)
    sector = SectorSerializer(read_only=True)
    latest_price = serializers.SerializerMethodField()
    
    class Meta:
        model = Stock
        fields = ['id', 'symbol', 'company_name', 'exchange', 'sector', 'is_active', 'latest_price']
    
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

class StockDetailSerializer(serializers.ModelSerializer):
    exchange = ExchangeSerializer(read_only=True)
    sector = SectorSerializer(read_only=True)
    latest_price = serializers.SerializerMethodField()
    historical_prices = serializers.SerializerMethodField()
    news = StockNewsSerializer(many=True, read_only=True)
    
    class Meta:
        model = Stock
        fields = [
            'id', 'symbol', 'company_name', 'exchange', 'sector', 'isin', 
            'listing_date', 'face_value', 'is_active', 'market_cap', 'pe_ratio', 
            'eps', 'dividend_yield', 'book_value', 'website', 'logo_url', 
            'description', 'latest_price', 'historical_prices', 'news'
        ]
    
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
        return StockPriceSerializer(prices, many=True).data
