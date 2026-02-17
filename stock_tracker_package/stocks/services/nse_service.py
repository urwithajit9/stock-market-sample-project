import requests
import logging
from datetime import datetime
from .data_fetcher import DataFetcherBase
from django.conf import settings

logger = logging.getLogger(__name__)

class NSEDataFetcher(DataFetcherBase):
    """Service for fetching data from NSE"""
    
    def __init__(self):
        self.session = self._create_session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
        }
        self.cookies = {}
        
    def _create_session(self):
        """Create and return a requests session"""
        session = requests.Session()
        return session
    
    def _get_cookies(self):
        """Get cookies required for NSE API calls"""
        try:
            response = self.session.get('https://www.nseindia.com/get-quotes/equity', 
                                       headers=self.headers, timeout=5)
            if response.status_code == 200:
                self.cookies = response.cookies
            return True
        except Exception as e:
            logger.error(f"Error getting NSE cookies: {str(e)}")
            return False
    
    def fetch_stock_data(self, symbol, exchange='NSE'):
        """Fetch stock data from NSE"""
        if not self.cookies:
            self._get_cookies()
            
        url = f'https://www.nseindia.com/api/quote-equity?symbol={symbol}'
        
        try:
            response = self.session.get(url, headers=self.headers, 
                                       cookies=self.cookies, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return self.validate_data(data)
            else:
                logger.error(f"NSE API returned status code {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error fetching NSE data for {symbol}: {str(e)}")
            return None
    
    def fetch_multiple_stocks(self, symbols, exchange='NSE'):
        """Fetch data for multiple stocks from NSE"""
        results = {}
        for symbol in symbols:
            data = self.fetch_stock_data(symbol, exchange)
            if data:
                results[symbol] = data
        return results
    
    def fetch_index_data(self, index_symbol, exchange='NSE'):
        """Fetch index data from NSE"""
        if not self.cookies:
            self._get_cookies()
            
        url = f'https://www.nseindia.com/api/equity-stockIndices?index={index_symbol}'
        
        try:
            response = self.session.get(url, headers=self.headers, 
                                       cookies=self.cookies, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return self.validate_index_data(data)
            else:
                logger.error(f"NSE API returned status code {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error fetching NSE index data for {index_symbol}: {str(e)}")
            return None
    
    def validate_data(self, data):
        """Validate and transform NSE data"""
        if not data or 'priceInfo' not in data:
            return None
            
        try:
            price_info = data.get('priceInfo', {})
            validated_data = {
                'symbol': data.get('symbol'),
                'open': price_info.get('open'),
                'high': price_info.get('intraDayHighLow', {}).get('high'),
                'low': price_info.get('intraDayHighLow', {}).get('low'),
                'close': price_info.get('lastPrice'),
                'volume': data.get('securityWiseDP', {}).get('quantityTraded'),
                'change': price_info.get('change'),
                'change_percent': price_info.get('pChange'),
                'timestamp': datetime.now(),
            }
            return validated_data
        except Exception as e:
            logger.error(f"Error validating NSE data: {str(e)}")
            return None
    
    def validate_index_data(self, data):
        """Validate and transform NSE index data"""
        if not data or 'data' not in data:
            return None
            
        try:
            index_data = data.get('data', [])[0] if data.get('data') else {}
            validated_data = {
                'symbol': index_data.get('indexSymbol'),
                'open': index_data.get('open'),
                'high': index_data.get('high'),
                'low': index_data.get('low'),
                'close': index_data.get('last'),
                'volume': index_data.get('volume'),
                'change': index_data.get('change'),
                'change_percent': index_data.get('perChange'),
                'timestamp': datetime.now(),
            }
            return validated_data
        except Exception as e:
            logger.error(f"Error validating NSE index data: {str(e)}")
            return None
