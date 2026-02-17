# Django Stock Tracker App - Requirements

#This file lists all the dependencies required to run the Stock Tracker application.

## Python Version
# - Python 3.8 or higher

## Core Dependencies
- Django==5.0.1
- djangorestframework==3.14.0
- channels==4.0.0
- celery==5.3.1
- django-celery-beat==2.5.0
- django-celery-results==2.5.1

## Data Fetching Dependencies
- requests==2.31.0
- yfinance==0.2.28
- beautifulsoup4==4.12.2

## WebSocket Dependencies
- channels-redis==4.1.0 (for production)
- daphne==4.0.0

## Other Dependencies
- Pillow==10.0.0 (for image handling)
- redis==4.6.0 (for production caching and channels)

## Development Dependencies
- django-debug-toolbar==4.2.0

# ## Installation
# ```bash
# pip install -r requirements.txt
# ```

# ## Running the Application
# ```bash
# # Apply migrations
# python manage.py migrate

# # Create superuser (optional)
# python manage.py createsuperuser

# # Load initial data (exchanges, indices)
# python manage.py loaddata initial_data.json

# # Run the development server
# python manage.py runserver
# ```

# ## Production Deployment
# For production deployment, additional configuration is required:
# - Set DEBUG=False in settings.py
# - Configure a proper database (PostgreSQL recommended)
# - Set up Redis for Channels and Celery
# - Use a production-ready ASGI server like Daphne
# - Set up static files serving with a web server
