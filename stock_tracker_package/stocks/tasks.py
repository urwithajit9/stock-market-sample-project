from celery import shared_task
from django.utils import timezone
from django.db import transaction
import logging
from ..models import Stock, StockPrice, Exchange
from ..services.factory import DataFetcherFactory
from market.models import MarketIndex, IndexPrice

logger = logging.getLogger(__name__)

@shared_task
def fetch_all_stock_data():
    """Fetch data for all active stocks"""
    active_stocks = Stock.objects.filter(is_active=True)
    
    # Group stocks by exchange for batch processing
    stocks_by_exchange = {}
    for stock in active_stocks:
        if stock.exchange.code not in stocks_by_exchange:
            stocks_by_exchange[stock.exchange.code] = []
        stocks_by_exchange[stock.exchange.code].append(stock)
    
    # Process each exchange group
    for exchange_code, stocks in stocks_by_exchange.items():
        fetch_stocks_for_exchange.delay(exchange_code, [stock.id for stock in stocks])
    
    return f"Scheduled data fetching for {active_stocks.count()} stocks"


@shared_task
def fetch_stocks_for_exchange(exchange_code, stock_ids, fallback_source=None):
    """Fetch data for stocks from a specific exchange"""
    try:
        exchange = Exchange.objects.get(code=exchange_code)
        stocks = Stock.objects.filter(id__in=stock_ids)
        
        # Get primary data fetcher
        try:
            fetcher = DataFetcherFactory.get_fetcher(exchange_code)
        except Exception as e:
            logger.error(f"Error creating primary fetcher for {exchange_code}: {str(e)}")
            if fallback_source:
                fetcher = DataFetcherFactory.get_fetcher(fallback_source)
            else:
                fetcher = DataFetcherFactory.get_fetcher('YAHOO')  # Default fallback
        
        # Process stocks in batches to avoid overwhelming the API
        batch_size = 10
        for i in range(0, len(stocks), batch_size):
            batch = stocks[i:i+batch_size]
            for stock in batch:
                fetch_and_save_stock_data.delay(stock.id, exchange_code, fallback_source)
            
        return f"Processed {len(stocks)} stocks for {exchange_code}"
    except Exception as e:
        logger.error(f"Error in fetch_stocks_for_exchange: {str(e)}")
        return f"Error: {str(e)}"


@shared_task
def fetch_and_save_stock_data(stock_id, primary_source, fallback_source=None):
    """Fetch and save data for a single stock"""
    try:
        stock = Stock.objects.get(id=stock_id)
        
        # Try primary source
        try:
            primary_fetcher = DataFetcherFactory.get_fetcher(primary_source)
            data = primary_fetcher.fetch_stock_data(stock.symbol, stock.exchange.code)
        except Exception as e:
            logger.error(f"Primary source error for {stock.symbol}: {str(e)}")
            data = None
        
        # Try fallback if primary failed
        if not data and fallback_source:
            try:
                fallback_fetcher = DataFetcherFactory.get_fetcher(fallback_source)
                data = fallback_fetcher.fetch_stock_data(stock.symbol, stock.exchange.code)
            except Exception as e:
                logger.error(f"Fallback source error for {stock.symbol}: {str(e)}")
                data = None
        
        # Try Yahoo as last resort
        if not data and primary_source != 'YAHOO' and fallback_source != 'YAHOO':
            try:
                yahoo_fetcher = DataFetcherFactory.get_fetcher('YAHOO')
                data = yahoo_fetcher.fetch_stock_data(stock.symbol, stock.exchange.code)
            except Exception as e:
                logger.error(f"Yahoo fallback error for {stock.symbol}: {str(e)}")
                return f"Failed to fetch data for {stock.symbol}"
        
        if not data:
            return f"No data available for {stock.symbol}"
        
        # Save the data
        with transaction.atomic():
            price = StockPrice(
                stock=stock,
                timestamp=timezone.now(),
                open=data['open'],
                high=data['high'],
                low=data['low'],
                close=data['close'],
                volume=data['volume'],
                change=data['change'],
                change_percent=data['change_percent']
            )
            price.save()
            
            # Update stock model with latest fundamentals if available
            if 'market_cap' in data and data['market_cap']:
                stock.market_cap = data['market_cap']
            if 'pe_ratio' in data and data['pe_ratio']:
                stock.pe_ratio = data['pe_ratio']
            stock.updated_at = timezone.now()
            stock.save(update_fields=['market_cap', 'pe_ratio', 'updated_at'])
            
            # Notify connected clients about the update
            notify_stock_update.delay(stock.id, price.id)
            
        return f"Successfully updated {stock.symbol}"
    except Exception as e:
        logger.error(f"Error in fetch_and_save_stock_data: {str(e)}")
        return f"Error: {str(e)}"


@shared_task
def fetch_market_indices():
    """Fetch data for all market indices"""
    indices = MarketIndex.objects.filter(is_active=True)
    
    for index in indices:
        fetch_and_save_index_data.delay(index.id)
    
    return f"Scheduled data fetching for {indices.count()} indices"


@shared_task
def fetch_and_save_index_data(index_id):
    """Fetch and save data for a single market index"""
    try:
        index = MarketIndex.objects.get(id=index_id)
        
        # Get appropriate fetcher
        try:
            fetcher = DataFetcherFactory.get_fetcher(index.exchange.code)
            data = fetcher.fetch_index_data(index.symbol, index.exchange.code)
        except Exception as e:
            logger.error(f"Error fetching index data for {index.symbol}: {str(e)}")
            
            # Try Yahoo as fallback
            try:
                yahoo_fetcher = DataFetcherFactory.get_fetcher('YAHOO')
                data = yahoo_fetcher.fetch_index_data(index.symbol, index.exchange.code)
            except Exception as e:
                logger.error(f"Yahoo fallback error for index {index.symbol}: {str(e)}")
                return f"Failed to fetch data for index {index.symbol}"
        
        if not data:
            return f"No data available for index {index.symbol}"
        
        # Save the data
        with transaction.atomic():
            price = IndexPrice(
                index=index,
                timestamp=timezone.now(),
                open=data['open'],
                high=data['high'],
                low=data['low'],
                close=data['close'],
                volume=data.get('volume'),
                change=data['change'],
                change_percent=data['change_percent']
            )
            price.save()
            
            # Notify connected clients about the update
            notify_index_update.delay(index.id, price.id)
            
        return f"Successfully updated index {index.symbol}"
    except Exception as e:
        logger.error(f"Error in fetch_and_save_index_data: {str(e)}")
        return f"Error: {str(e)}"


@shared_task
def notify_stock_update(stock_id, price_id):
    """Notify connected clients about stock price update"""
    # This will be implemented when we set up Django Channels
    logger.info(f"Stock update notification for stock_id={stock_id}, price_id={price_id}")
    return f"Notification queued for stock_id={stock_id}"


@shared_task
def notify_index_update(index_id, price_id):
    """Notify connected clients about index price update"""
    # This will be implemented when we set up Django Channels
    logger.info(f"Index update notification for index_id={index_id}, price_id={price_id}")
    return f"Notification queued for index_id={index_id}"


@shared_task
def check_stock_alerts(stock_id, current_price):
    """Check if any alerts should be triggered for this stock"""
    # This will be implemented when we set up alerts
    logger.info(f"Checking alerts for stock_id={stock_id}, price={current_price}")
    return f"Alert check completed for stock_id={stock_id}"
