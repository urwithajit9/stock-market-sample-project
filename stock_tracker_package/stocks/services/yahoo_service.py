import logging
import yfinance as yf
from datetime import datetime
from .data_fetcher import DataFetcherBase

logger = logging.getLogger(__name__)

class YahooFinanceDataFetcher(DataFetcherBase):
    """Service for fetching data from Yahoo Finance"""
    
    def fetch_stock_data(self, symbol, exchange=None):
        """Fetch stock data from Yahoo Finance"""
        # Adjust symbol format for Yahoo Finance
        yahoo_symbol = self._format_symbol(symbol, exchange)
            
        try:
            stock = yf.Ticker(yahoo_symbol)
            data = stock.info
            history = stock.history(period="1d")
            
            if history.empty:
                logger.warning(f"No history data available for {yahoo_symbol}")
                return None
                
            return self.validate_data(data, history, symbol)
        except Exception as e:
            logger.error(f"Error fetching Yahoo Finance data for {symbol}: {str(e)}")
            return None
    
    def fetch_multiple_stocks(self, symbols, exchange=None):
        """Fetch data for multiple stocks from Yahoo Finance"""
        results = {}
        for symbol in symbols:
            data = self.fetch_stock_data(symbol, exchange)
            if data:
                results[symbol] = data
        return results
    
    def fetch_index_data(self, index_symbol, exchange=None):
        """Fetch index data from Yahoo Finance"""
        # Map common indices to Yahoo Finance symbols
        index_map = {
            'NIFTY50': '^NSEI',
            'NIFTY': '^NSEI',
            'SENSEX': '^BSESN',
            'NIFTYNEXT50': '^NSMIDCP',
        }
        
        yahoo_symbol = index_map.get(index_symbol.upper(), index_symbol)
        
        try:
            index = yf.Ticker(yahoo_symbol)
            data = index.info
            history = index.history(period="1d")
            
            if history.empty:
                logger.warning(f"No history data available for index {yahoo_symbol}")
                return None
                
            return self.validate_index_data(data, history, index_symbol)
        except Exception as e:
            logger.error(f"Error fetching Yahoo Finance index data for {index_symbol}: {str(e)}")
            return None
    
    def validate_data(self, data, history, original_symbol):
        """Validate and transform Yahoo Finance data"""
        try:
            if history.empty:
                return None
                
            last_row = history.iloc[-1]
            first_row = history.iloc[0]
            
            # Calculate change
            change = last_row.get('Close') - first_row.get('Open') if len(history) > 0 else 0
            change_percent = ((last_row.get('Close') - first_row.get('Open')) / first_row.get('Open') * 100) if len(history) > 0 and first_row.get('Open') > 0 else 0
            
            validated_data = {
                'symbol': original_symbol,
                'open': float(last_row.get('Open')),
                'high': float(last_row.get('High')),
                'low': float(last_row.get('Low')),
                'close': float(last_row.get('Close')),
                'volume': int(last_row.get('Volume')),
                'change': float(change),
                'change_percent': float(change_percent),
                'timestamp': datetime.now(),
                # Additional data if available
                'market_cap': data.get('marketCap'),
                'pe_ratio': data.get('trailingPE'),
                'eps': data.get('trailingEps'),
                'dividend_yield': data.get('dividendYield', 0) * 100 if data.get('dividendYield') else None,
            }
            return validated_data
        except Exception as e:
            logger.error(f"Error validating Yahoo Finance data: {str(e)}")
            return None
    
    def validate_index_data(self, data, history, original_symbol):
        """Validate and transform Yahoo Finance index data"""
        try:
            if history.empty:
                return None
                
            last_row = history.iloc[-1]
            first_row = history.iloc[0]
            
            # Calculate change
            change = last_row.get('Close') - first_row.get('Open') if len(history) > 0 else 0
            change_percent = ((last_row.get('Close') - first_row.get('Open')) / first_row.get('Open') * 100) if len(history) > 0 and first_row.get('Open') > 0 else 0
            
            validated_data = {
                'symbol': original_symbol,
                'open': float(last_row.get('Open')),
                'high': float(last_row.get('High')),
                'low': float(last_row.get('Low')),
                'close': float(last_row.get('Close')),
                'volume': int(last_row.get('Volume')) if 'Volume' in last_row else None,
                'change': float(change),
                'change_percent': float(change_percent),
                'timestamp': datetime.now(),
            }
            return validated_data
        except Exception as e:
            logger.error(f"Error validating Yahoo Finance index data: {str(e)}")
            return None
    
    def _format_symbol(self, symbol, exchange):
        """Format symbol for Yahoo Finance API"""
        if exchange == 'NSE':
            return f"{symbol}.NS"
        elif exchange == 'BSE':
            return f"{symbol}.BO"
        else:
            return symbol
