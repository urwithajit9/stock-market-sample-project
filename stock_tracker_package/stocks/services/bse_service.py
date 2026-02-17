import requests
import logging
from datetime import datetime
from .data_fetcher import DataFetcherBase
from django.conf import settings

logger = logging.getLogger(__name__)

class BSEDataFetcher(DataFetcherBase):
    """Service for fetching data from BSE"""
    
    def __init__(self, api_key=None):
        self.session = self._create_session()
        self.api_key = api_key or getattr(settings, 'BSE_API_KEY', None)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json',
        }
        
    def _create_session(self):
        """Create and return a requests session"""
        session = requests.Session()
        return session
    
    def fetch_stock_data(self, symbol, exchange='BSE'):
        """Fetch stock data from BSE"""
        # Convert symbol to BSE scrip code if needed
        scrip_code = self._get_scrip_code(symbol)
        if not scrip_code:
            return None
            
        url = f'https://api.bseindia.com/BseIndiaAPI/api/StockReachGraph/w?scripcode={scrip_code}'
        
        try:
            response = self.session.get(url, headers=self.headers, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return self.validate_data(data, symbol)
            else:
                logger.error(f"BSE API returned status code {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error fetching BSE data for {symbol}: {str(e)}")
            return None
    
    def fetch_multiple_stocks(self, symbols, exchange='BSE'):
        """Fetch data for multiple stocks from BSE"""
        results = {}
        for symbol in symbols:
            data = self.fetch_stock_data(symbol, exchange)
            if data:
                results[symbol] = data
        return results
    
    def fetch_index_data(self, index_symbol, exchange='BSE'):
        """Fetch index data from BSE"""
        url = 'https://api.bseindia.com/BseIndiaAPI/api/Sensex/GetSensexData'
        if index_symbol.upper() != 'SENSEX':
            logger.warning(f"BSE fetcher only supports SENSEX index, not {index_symbol}")
            return None
            
        try:
            response = self.session.get(url, headers=self.headers, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return self.validate_index_data(data)
            else:
                logger.error(f"BSE API returned status code {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error fetching BSE index data: {str(e)}")
            return None
    
    def _get_scrip_code(self, symbol):
        """Convert symbol to BSE scrip code"""
        # This would typically query a mapping table in the database
        # For now, we'll assume the symbol is the scrip code
        return symbol
    
    def validate_data(self, data, symbol):
        """Validate and transform BSE data"""
        if not data or 'CurrRate' not in data:
            return None
            
        try:
            validated_data = {
                'symbol': symbol,
                'open': data.get('Open'),
                'high': data.get('High'),
                'low': data.get('Low'),
                'close': data.get('CurrRate'),
                'volume': data.get('Volume'),
                'change': data.get('Change'),
                'change_percent': data.get('PerChange'),
                'timestamp': datetime.now(),
            }
            return validated_data
        except Exception as e:
            logger.error(f"Error validating BSE data: {str(e)}")
            return None
    
    def validate_index_data(self, data):
        """Validate and transform BSE index data"""
        if not data:
            return None
            
        try:
            validated_data = {
                'symbol': 'SENSEX',
                'open': data.get('Open'),
                'high': data.get('High'),
                'low': data.get('Low'),
                'close': data.get('IndexValue'),
                'volume': None,  # BSE doesn't provide volume for SENSEX
                'change': data.get('Change'),
                'change_percent': data.get('ChangePercent'),
                'timestamp': datetime.now(),
            }
            return validated_data
        except Exception as e:
            logger.error(f"Error validating BSE index data: {str(e)}")
            return None
