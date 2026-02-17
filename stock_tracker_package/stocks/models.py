from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid


class Exchange(models.Model):
    """
    Represents a stock exchange (NSE or BSE)
    """
    EXCHANGE_CHOICES = [
        ('NSE', 'National Stock Exchange'),
        ('BSE', 'Bombay Stock Exchange'),
    ]
    
    code = models.CharField(max_length=10, primary_key=True)
    name = models.CharField(max_length=100)
    country = models.CharField(max_length=50)
    timezone = models.CharField(max_length=50)
    opening_time = models.TimeField()
    closing_time = models.TimeField()
    website = models.URLField()
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['code']),
        ]
        
    def __str__(self):
        return f"{self.name} ({self.code})"


class Sector(models.Model):
    """
    Represents industry sectors for stocks
    """
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['name']),
        ]
        
    def __str__(self):
        return self.name


class Stock(models.Model):
    """
    Represents a stock listed on an exchange
    """
    symbol = models.CharField(max_length=20)
    company_name = models.CharField(max_length=255)
    exchange = models.ForeignKey(Exchange, on_delete=models.CASCADE, related_name='stocks')
    sector = models.ForeignKey(Sector, on_delete=models.SET_NULL, null=True, related_name='stocks')
    isin = models.CharField(max_length=12, unique=True, help_text="International Securities Identification Number")
    listing_date = models.DateField(null=True, blank=True)
    face_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    market_cap = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    pe_ratio = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    eps = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dividend_yield = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    book_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    website = models.URLField(blank=True, null=True)
    logo_url = models.URLField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('symbol', 'exchange')
        indexes = [
            models.Index(fields=['symbol']),
            models.Index(fields=['exchange', 'symbol']),
            models.Index(fields=['sector']),
            models.Index(fields=['is_active']),
        ]
        
    def __str__(self):
        return f"{self.company_name} ({self.exchange.code}:{self.symbol})"
    
    @property
    def current_price(self):
        """Returns the latest price for this stock"""
        latest_price = self.prices.order_by('-timestamp').first()
        return latest_price.close if latest_price else None


class StockPrice(models.Model):
    """
    Represents price data for a stock at a specific point in time
    """
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='prices')
    timestamp = models.DateTimeField(default=timezone.now)
    open = models.DecimalField(max_digits=12, decimal_places=2)
    high = models.DecimalField(max_digits=12, decimal_places=2)
    low = models.DecimalField(max_digits=12, decimal_places=2)
    close = models.DecimalField(max_digits=12, decimal_places=2)
    volume = models.BigIntegerField()
    change = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    change_percent = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['stock', 'timestamp']),
            models.Index(fields=['timestamp']),
        ]
        
    def __str__(self):
        return f"{self.stock.symbol} - {self.timestamp} - ₹{self.close}"
    
    def save(self, *args, **kwargs):
        """Calculate change and change_percent if not provided"""
        if not self.change or not self.change_percent:
            previous_price = StockPrice.objects.filter(
                stock=self.stock,
                timestamp__lt=self.timestamp
            ).order_by('-timestamp').first()
            
            if previous_price:
                self.change = self.close - previous_price.close
                if previous_price.close > 0:
                    self.change_percent = (self.change / previous_price.close) * 100
            
        super().save(*args, **kwargs)


class StockNews(models.Model):
    """
    Stores news articles related to stocks
    """
    title = models.CharField(max_length=255)
    content = models.TextField()
    source = models.CharField(max_length=100)
    url = models.URLField()
    published_at = models.DateTimeField()
    stocks = models.ManyToManyField(Stock, related_name='news')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Stock News"
        indexes = [
            models.Index(fields=['published_at']),
            models.Index(fields=['source']),
        ]
        
    def __str__(self):
        return self.title
