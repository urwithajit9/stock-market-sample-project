import logging
from abc import ABC, abstractmethod
from datetime import datetime
from django.conf import settings

logger = logging.getLogger(__name__)

class DataFetcherBase(ABC):
    """Base class for all data fetcher services"""
    
    @abstractmethod
    def fetch_stock_data(self, symbol, exchange):
        """Fetch data for a single stock"""
        pass
    
    @abstractmethod
    def fetch_multiple_stocks(self, symbols, exchange):
        """Fetch data for multiple stocks"""
        pass
    
    @abstractmethod
    def fetch_index_data(self, index_symbol, exchange):
        """Fetch data for a market index"""
        pass
    
    @abstractmethod
    def validate_data(self, data):
        """Validate fetched data"""
        pass
