from django.db import models
from django.utils import timezone
from stocks.models import Exchange


class MarketIndex(models.Model):
    """
    Represents a market index (e.g., NIFTY 50, SENSEX)
    """
    name = models.CharField(max_length=100)
    symbol = models.CharField(max_length=20)
    exchange = models.ForeignKey(Exchange, on_delete=models.CASCADE, related_name='indices')
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Market Indices"
        indexes = [
            models.Index(fields=['symbol']),
            models.Index(fields=['exchange']),
        ]
        
    def __str__(self):
        return f"{self.name} ({self.symbol})"


class IndexPrice(models.Model):
    """
    Represents price data for a market index at a specific point in time
    """
    index = models.ForeignKey(MarketIndex, on_delete=models.CASCADE, related_name='prices')
    timestamp = models.DateTimeField(default=timezone.now)
    open = models.DecimalField(max_digits=12, decimal_places=2)
    high = models.DecimalField(max_digits=12, decimal_places=2)
    low = models.DecimalField(max_digits=12, decimal_places=2)
    close = models.DecimalField(max_digits=12, decimal_places=2)
    volume = models.BigIntegerField(null=True, blank=True)
    change = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    change_percent = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['index', 'timestamp']),
            models.Index(fields=['timestamp']),
        ]
        
    def __str__(self):
        return f"{self.index.symbol} - {self.timestamp} - {self.close}"
