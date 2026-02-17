from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404, redirect
from django.http import JsonResponse
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Watchlist, StockAlert
from .serializers import WatchlistSerializer, WatchlistCreateSerializer, StockAlertSerializer
from stocks.models import Stock

class WatchlistListView(LoginRequiredMixin, ListView):
    """View for displaying user's watchlists"""
    model = Watchlist
    template_name = 'watchlist/watchlist_list.html'
    context_object_name = 'watchlists'
    
    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'My Watchlists'
        return context


class WatchlistDetailView(LoginRequiredMixin, DetailView):
    """View for displaying stocks in a watchlist"""
    model = Watchlist
    template_name = 'watchlist/watchlist_detail.html'
    context_object_name = 'watchlist'
    
    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        watchlist = self.object
        context['page_title'] = f"Watchlist: {watchlist.name}"
        
        # Get stocks with latest prices
        stocks = watchlist.stocks.all().select_related('exchange', 'sector')
        context['stocks'] = stocks
        
        return context


class WatchlistCreateView(LoginRequiredMixin, CreateView):
    """View for creating a new watchlist"""
    model = Watchlist
    template_name = 'watchlist/watchlist_form.html'
    fields = ['name', 'is_default']
    success_url = reverse_lazy('watchlist_list')
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Create Watchlist'
        return context


class WatchlistUpdateView(LoginRequiredMixin, UpdateView):
    """View for updating a watchlist"""
    model = Watchlist
    template_name = 'watchlist/watchlist_form.html'
    fields = ['name', 'is_default']
    
    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user)
    
    def get_success_url(self):
        return reverse_lazy('watchlist_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Edit Watchlist'
        return context


class WatchlistDeleteView(LoginRequiredMixin, DeleteView):
    """View for deleting a watchlist"""
    model = Watchlist
    template_name = 'watchlist/watchlist_confirm_delete.html'
    success_url = reverse_lazy('watchlist_list')
    
    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Delete Watchlist'
        return context


# AJAX views for watchlist management
def add_to_watchlist(request):
    """Add a stock to watchlist via AJAX"""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Authentication required'}, status=401)
    
    if request.method == 'POST':
        stock_id = request.POST.get('stock_id')
        watchlist_id = request.POST.get('watchlist_id')
        
        try:
            stock = Stock.objects.get(id=stock_id)
            
            # If no watchlist specified, use default or create one
            if not watchlist_id:
                watchlist, created = Watchlist.objects.get_or_create(
                    user=request.user,
                    is_default=True,
                    defaults={'name': 'My Watchlist'}
                )
            else:
                watchlist = Watchlist.objects.get(id=watchlist_id, user=request.user)
            
            # Add stock to watchlist
            watchlist.stocks.add(stock)
            
            return JsonResponse({
                'success': True,
                'message': f'{stock.symbol} added to {watchlist.name}'
            })
        except Stock.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Stock not found'}, status=404)
        except Watchlist.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Watchlist not found'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


def remove_from_watchlist(request):
    """Remove a stock from watchlist via AJAX"""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Authentication required'}, status=401)
    
    if request.method == 'POST':
        stock_id = request.POST.get('stock_id')
        watchlist_id = request.POST.get('watchlist_id')
        
        try:
            stock = Stock.objects.get(id=stock_id)
            watchlist = Watchlist.objects.get(id=watchlist_id, user=request.user)
            
            # Remove stock from watchlist
            watchlist.stocks.remove(stock)
            
            return JsonResponse({
                'success': True,
                'message': f'{stock.symbol} removed from {watchlist.name}'
            })
        except Stock.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Stock not found'}, status=404)
        except Watchlist.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Watchlist not found'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


# API ViewSets
class WatchlistViewSet(viewsets.ModelViewSet):
    """API endpoint for watchlists"""
    serializer_class = WatchlistSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return WatchlistCreateSerializer
        return WatchlistSerializer
    
    @action(detail=True, methods=['post'])
    def add_stock(self, request, pk=None):
        """Add a stock to the watchlist"""
        watchlist = self.get_object()
        stock_id = request.data.get('stock_id')
        
        try:
            stock = Stock.objects.get(id=stock_id)
            watchlist.stocks.add(stock)
            return Response({'status': 'stock added'})
        except Stock.DoesNotExist:
            return Response({'error': 'Stock not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['post'])
    def remove_stock(self, request, pk=None):
        """Remove a stock from the watchlist"""
        watchlist = self.get_object()
        stock_id = request.data.get('stock_id')
        
        try:
            stock = Stock.objects.get(id=stock_id)
            watchlist.stocks.remove(stock)
            return Response({'status': 'stock removed'})
        except Stock.DoesNotExist:
            return Response({'error': 'Stock not found'}, status=status.HTTP_404_NOT_FOUND)


class StockAlertViewSet(viewsets.ModelViewSet):
    """API endpoint for stock alerts"""
    serializer_class = StockAlertSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return StockAlert.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
