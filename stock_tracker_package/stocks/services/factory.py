import logging
from .nse_service import NSEDataFetcher
from .bse_service import BSEDataFetcher
from .yahoo_service import YahooFinanceDataFetcher

logger = logging.getLogger(__name__)

class DataFetcherFactory:
    """Factory for creating appropriate data fetcher instances"""
    
    @staticmethod
    def get_fetcher(source, **kwargs):
        """Return appropriate data fetcher based on source"""
        if source.upper() == 'NSE':
            return NSEDataFetcher()
        elif source.upper() == 'BSE':
            return BSEDataFetcher(api_key=kwargs.get('api_key'))
        elif source.upper() == 'YAHOO':
            return YahooFinanceDataFetcher()
        else:
            raise ValueError(f"Unsupported data source: {source}")
