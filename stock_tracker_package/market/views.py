from django.views.generic import ListView, DetailView
from django.db.models import Subquery, OuterRef
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import MarketIndex, IndexPrice
from .serializers import MarketIndexListSerializer, MarketIndexDetailSerializer, IndexPriceSerializer
import json
from django.utils import timezone
import datetime

class MarketOverviewView(ListView):
    """View for displaying market indices overview"""
    model = MarketIndex
    template_name = 'market/market_overview.html'
    context_object_name = 'indices'

    def get_queryset(self):
        queryset = MarketIndex.objects.filter(is_active=True).select_related('exchange')
        
        # Get latest price for each index efficiently
        latest_prices = IndexPrice.objects.filter(
            index=OuterRef('pk')
        ).order_by('-timestamp').values('close', 'change', 'change_percent')[:1]
        
        queryset = queryset.annotate(
            latest_price=Subquery(latest_prices.values('close')),
            price_change=Subquery(latest_prices.values('change')),
            price_change_percent=Subquery(latest_prices.values('change_percent')),
        )
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Market Overview'
        return context


class MarketIndexDetailView(DetailView):
    """View for displaying detailed information for a single market index"""
    model = MarketIndex
    template_name = 'market/index_detail.html'
    context_object_name = 'index'
    
    def get_object(self):
        symbol = self.kwargs.get('symbol')
        return MarketIndex.objects.select_related('exchange').get(symbol=symbol)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        index = self.object
        context['page_title'] = f"{index.name} ({index.symbol})"
        
        # Get latest price
        latest_price = index.prices.order_by('-timestamp').first()
        context['latest_price'] = latest_price
        
        # Get historical data for chart (e.g., last 1 year)
        one_year_ago = timezone.now() - datetime.timedelta(days=365)
        historical_data = index.prices.filter(timestamp__gte=one_year_ago).order_by('timestamp')
        
        # Format data for Chart.js
        chart_labels = [p.timestamp.strftime('%Y-%m-%d') for p in historical_data]
        chart_data = [float(p.close) for p in historical_data]
        context['chart_labels_json'] = json.dumps(chart_labels)
        context['chart_data_json'] = json.dumps(chart_data)
        
        return context


# API ViewSets
class MarketIndexViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for market indices"""
    queryset = MarketIndex.objects.filter(is_active=True)
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return MarketIndexListSerializer
        return MarketIndexDetailSerializer
    
    def get_queryset(self):
        queryset = MarketIndex.objects.filter(is_active=True).select_related('exchange')
        
        # Filtering
        exchange = self.request.query_params.get('exchange')
        
        if exchange:
            queryset = queryset.filter(exchange__code=exchange)
            
        return queryset
    
    @action(detail=True, methods=['get'])
    def prices(self, request, pk=None):
        """Get historical prices for an index"""
        index = self.get_object()
        days = int(request.query_params.get('days', 30))
        start_date = timezone.now() - datetime.timedelta(days=days)
        
        prices = IndexPrice.objects.filter(
            index=index,
            timestamp__gte=start_date
        ).order_by('timestamp')
        
        serializer = IndexPriceSerializer(prices, many=True)
        return Response(serializer.data)
