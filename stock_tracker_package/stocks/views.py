from django.views.generic import ListView, DetailView
from django.db.models import Q, Subquery, OuterRef
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Stock, StockPrice, Exchange, Sector, StockNews
from .serializers import (
    StockListSerializer, 
    StockDetailSerializer, 
    ExchangeSerializer,
    SectorSerializer,
    StockNewsSerializer
)
import json
from django.utils import timezone
import datetime

class StockListView(ListView):
    """View for displaying a paginated list of stocks"""
    model = Stock
    template_name = 'stocks/stock_list.html'
    context_object_name = 'stocks'
    paginate_by = 50

    def get_queryset(self):
        queryset = Stock.objects.filter(is_active=True).select_related('exchange', 'sector')
        
        # Get latest price for each stock efficiently
        latest_prices = StockPrice.objects.filter(
            stock=OuterRef('pk')
        ).order_by('-timestamp').values('close', 'change', 'change_percent')[:1]
        
        queryset = queryset.annotate(
            latest_price=Subquery(latest_prices.values('close')),
            price_change=Subquery(latest_prices.values('change')),
            price_change_percent=Subquery(latest_prices.values('change_percent')),
        )
        
        # Filtering logic
        query = self.request.GET.get('q')
        exchange_filter = self.request.GET.get('exchange')
        sector_filter = self.request.GET.get('sector')
        
        if query:
            queryset = queryset.filter(
                Q(symbol__icontains=query) | Q(company_name__icontains=query)
            )
        if exchange_filter:
            queryset = queryset.filter(exchange__code=exchange_filter)
        if sector_filter:
            queryset = queryset.filter(sector__id=sector_filter)
        
        # Sorting logic
        sort_by = self.request.GET.get('sort', 'symbol')
        sort_dir = self.request.GET.get('dir', 'asc')
        
        if sort_dir == 'desc':
            sort_by = f"-{sort_by}"
            
        queryset = queryset.order_by(sort_by)
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Stock List'
        context['exchanges'] = Exchange.objects.all()
        context['sectors'] = Sector.objects.all()
        context['current_exchange'] = self.request.GET.get('exchange', '')
        context['current_sector'] = self.request.GET.get('sector', '')
        context['query'] = self.request.GET.get('q', '')
        return context


class StockDetailView(DetailView):
    """View for displaying detailed information for a single stock"""
    model = Stock
    template_name = 'stocks/stock_detail.html'
    context_object_name = 'stock'
    
    def get_object(self):
        exchange_code = self.kwargs.get('exchange')
        symbol = self.kwargs.get('symbol')
        return Stock.objects.select_related('exchange', 'sector').get(
            exchange__code=exchange_code,
            symbol=symbol
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        stock = self.object
        context['page_title'] = f"{stock.company_name} ({stock.symbol})"
        
        # Get latest price
        latest_price = stock.prices.order_by('-timestamp').first()
        context['latest_price'] = latest_price
        
        # Get historical data for chart (e.g., last 1 year)
        one_year_ago = timezone.now() - datetime.timedelta(days=365)
        historical_data = stock.prices.filter(timestamp__gte=one_year_ago).order_by('timestamp')
        
        # Format data for Chart.js
        chart_labels = [p.timestamp.strftime('%Y-%m-%d') for p in historical_data]
        chart_data = [float(p.close) for p in historical_data]
        context['chart_labels_json'] = json.dumps(chart_labels)
        context['chart_data_json'] = json.dumps(chart_data)
        
        # Get related news
        context['news'] = StockNews.objects.filter(stocks=stock).order_by('-published_at')[:10]
        
        # Check if stock is in user's watchlist
        if self.request.user.is_authenticated:
            context['in_watchlist'] = stock.watchlists.filter(user=self.request.user).exists()
        
        return context


# API ViewSets
class StockViewSet(viewsets.ModelViewSet):
    """API endpoint for stocks"""
    queryset = Stock.objects.all()
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return StockListSerializer
        return StockDetailSerializer
    
    def get_queryset(self):
        queryset = Stock.objects.filter(is_active=True).select_related('exchange', 'sector')
        
        # Filtering
        exchange = self.request.query_params.get('exchange')
        sector = self.request.query_params.get('sector')
        query = self.request.query_params.get('q')
        
        if exchange:
            queryset = queryset.filter(exchange__code=exchange)
        if sector:
            queryset = queryset.filter(sector__id=sector)
        if query:
            queryset = queryset.filter(
                Q(symbol__icontains=query) | Q(company_name__icontains=query)
            )
            
        return queryset
    
    @action(detail=True, methods=['get'])
    def prices(self, request, pk=None):
        """Get historical prices for a stock"""
        stock = self.get_object()
        days = int(request.query_params.get('days', 30))
        start_date = timezone.now() - datetime.timedelta(days=days)
        
        prices = StockPrice.objects.filter(
            stock=stock,
            timestamp__gte=start_date
        ).order_by('timestamp')
        
        from .serializers import StockPriceSerializer
        serializer = StockPriceSerializer(prices, many=True)
        return Response(serializer.data)


class ExchangeViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for exchanges"""
    queryset = Exchange.objects.all()
    serializer_class = ExchangeSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class SectorViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for sectors"""
    queryset = Sector.objects.all()
    serializer_class = SectorSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class StockNewsViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for stock news"""
    queryset = StockNews.objects.all().order_by('-published_at')
    serializer_class = StockNewsSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        queryset = StockNews.objects.all().order_by('-published_at')
        
        # Filter by stock
        stock_id = self.request.query_params.get('stock')
        if stock_id:
            queryset = queryset.filter(stocks__id=stock_id)
            
        return queryset
