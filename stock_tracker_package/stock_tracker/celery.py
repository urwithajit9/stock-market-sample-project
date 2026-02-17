from django.conf import settings
from celery import Celery
import os

# Set the default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stock_tracker.settings')

# Create the Celery app
app = Celery('stock_tracker')

# Use Django settings for Celery
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load tasks from all registered Django apps
app.autodiscover_tasks()

# Configure Celery Beat schedule
app.conf.beat_schedule = {
    'fetch-all-stocks-every-minute': {
        'task': 'stocks.tasks.fetch_all_stock_data',
        'schedule': 60.0,  # Every minute
    },
    'fetch-market-indices-every-30-seconds': {
        'task': 'stocks.tasks.fetch_market_indices',
        'schedule': 30.0,  # Every 30 seconds
    },
}

# Other Celery settings
app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    worker_max_tasks_per_child=1000,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_time_limit=120,  # 2 minutes
    task_soft_time_limit=100,  # 1 minute 40 seconds
)
