from django.db import models
from django.contrib.auth.models import User
from stocks.models import Stock
import uuid


class Watchlist(models.Model):
    """
    Represents a user's watchlist of stocks
    """
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watchlists')
    stocks = models.ManyToManyField(Stock, related_name='watchlists')
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('name', 'user')
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['is_default']),
        ]
        
    def __str__(self):
        return f"{self.name} ({self.user.username})"


class StockAlert(models.Model):
    """
    Represents price alerts set by users for specific stocks
    """
    ALERT_TYPES = [
        ('PRICE_ABOVE', 'Price Above'),
        ('PRICE_BELOW', 'Price Below'),
        ('PERCENT_CHANGE', 'Percent Change'),
        ('VOLUME_ABOVE', 'Volume Above'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='stock_alerts')
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='alerts')
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    value = models.DecimalField(max_digits=12, decimal_places=2)
    is_active = models.BooleanField(default=True)
    is_triggered = models.BooleanField(default=False)
    triggered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['stock']),
            models.Index(fields=['is_active']),
            models.Index(fields=['is_triggered']),
        ]
        
    def __str__(self):
        return f"{self.stock.symbol} {self.get_alert_type_display()} {self.value}"
