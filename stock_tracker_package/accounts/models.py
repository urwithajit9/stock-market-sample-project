from django.db import models
from django.contrib.auth.models import User
from stocks.models import Exchange

class UserPreference(models.Model):
    """
    Stores user preferences for the application
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')
    default_exchange = models.ForeignKey(Exchange, on_delete=models.SET_NULL, null=True, blank=True)
    refresh_interval = models.IntegerField(default=30, help_text="Refresh interval in seconds")
    enable_notifications = models.BooleanField(default=True)
    dark_mode = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Preferences for {self.user.username}"
