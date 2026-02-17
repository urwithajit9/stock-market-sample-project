from rest_framework import serializers
from .models import Watchlist, StockAlert
from stocks.serializers import StockListSerializer

class WatchlistSerializer(serializers.ModelSerializer):
    stocks = StockListSerializer(many=True, read_only=True)
    
    class Meta:
        model = Watchlist
        fields = ['id', 'name', 'user', 'stocks', 'is_default', 'created_at', 'updated_at']
        read_only_fields = ['user']
    
    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['user'] = user
        return super().create(validated_data)

class WatchlistCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Watchlist
        fields = ['id', 'name', 'is_default']

class StockAlertSerializer(serializers.ModelSerializer):
    stock_symbol = serializers.SerializerMethodField()
    stock_exchange = serializers.SerializerMethodField()
    
    class Meta:
        model = StockAlert
        fields = ['id', 'stock', 'stock_symbol', 'stock_exchange', 'alert_type', 'value', 
                 'is_active', 'is_triggered', 'triggered_at', 'created_at']
        read_only_fields = ['user', 'is_triggered', 'triggered_at']
    
    def get_stock_symbol(self, obj):
        return obj.stock.symbol
    
    def get_stock_exchange(self, obj):
        return obj.stock.exchange.code
    
    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['user'] = user
        return super().create(validated_data)
