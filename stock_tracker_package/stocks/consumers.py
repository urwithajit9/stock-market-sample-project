import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from stocks.models import Stock
from market.models import MarketIndex
from watchlist.models import Watchlist

class StockConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for stock price updates"""
    
    async def connect(self):
        """Handle WebSocket connection"""
        self.user = self.scope['user']
        self.groups = []
        
        # Accept the connection
        await self.accept()
        
        # Get parameters from URL route
        self.symbol = self.scope['url_route']['kwargs'].get('symbol')
        self.exchange = self.scope['url_route']['kwargs'].get('exchange')
        self.watchlist_id = self.scope['url_route']['kwargs'].get('watchlist_id')
        
        # Join appropriate groups based on parameters
        if self.symbol and self.exchange:
            # Subscribe to specific stock
            group_name = f"stock_{self.symbol}_{self.exchange}"
            await self.channel_layer.group_add(group_name, self.channel_name)
            self.groups.append(group_name)
        elif self.exchange:
            # Subscribe to all stocks in an exchange
            group_name = f"exchange_{self.exchange}"
            await self.channel_layer.group_add(group_name, self.channel_name)
            self.groups.append(group_name)
        elif self.watchlist_id and not self.user.is_anonymous:
            # Subscribe to stocks in user's watchlist
            watchlist_stocks = await self.get_watchlist_stocks(self.watchlist_id)
            for stock in watchlist_stocks:
                group_name = f"stock_{stock['symbol']}_{stock['exchange']}"
                await self.channel_layer.group_add(group_name, self.channel_name)
                self.groups.append(group_name)
        else:
            # Subscribe to market-wide updates (indices)
            group_name = "market_indices"
            await self.channel_layer.group_add(group_name, self.channel_name)
            self.groups.append(group_name)
        
        # If authenticated, join user-specific group for alerts
        if not self.user.is_anonymous:
            user_group = f"user_{self.user.id}"
            await self.channel_layer.group_add(user_group, self.channel_name)
            self.groups.append(user_group)
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection"""
        # Leave all groups
        for group_name in self.groups:
            await self.channel_layer.group_discard(group_name, self.channel_name)
    
    async def receive(self, text_data):
        """Handle messages from WebSocket client"""
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'subscribe_stock':
                # Subscribe to additional stock
                symbol = data.get('symbol')
                exchange = data.get('exchange')
                if symbol and exchange:
                    group_name = f"stock_{symbol}_{exchange}"
                    await self.channel_layer.group_add(group_name, self.channel_name)
                    self.groups.append(group_name)
                    
                    # Send confirmation
                    await self.send(text_data=json.dumps({
                        'type': 'subscription_confirmed',
                        'symbol': symbol,
                        'exchange': exchange
                    }))
            
            elif message_type == 'unsubscribe_stock':
                # Unsubscribe from stock
                symbol = data.get('symbol')
                exchange = data.get('exchange')
                if symbol and exchange:
                    group_name = f"stock_{symbol}_{exchange}"
                    if group_name in self.groups:
                        await self.channel_layer.group_discard(group_name, self.channel_name)
                        self.groups.remove(group_name)
                        
                        # Send confirmation
                        await self.send(text_data=json.dumps({
                            'type': 'unsubscription_confirmed',
                            'symbol': symbol,
                            'exchange': exchange
                        }))
        
        except json.JSONDecodeError:
            # Invalid JSON, ignore
            pass
    
    async def send_stock_update(self, event):
        """Send stock update to WebSocket client"""
        data = event['data']
        await self.send(text_data=json.dumps(data))
    
    async def send_index_update(self, event):
        """Send index update to WebSocket client"""
        data = event['data']
        await self.send(text_data=json.dumps(data))
    
    async def send_notification(self, event):
        """Send notification to WebSocket client"""
        data = event['data']
        await self.send(text_data=json.dumps(data))
    
    @database_sync_to_async
    def get_watchlist_stocks(self, watchlist_id):
        """Get stocks in a watchlist"""
        try:
            if self.user.is_anonymous:
                return []
                
            watchlist = Watchlist.objects.get(id=watchlist_id, user=self.user)
            stocks = watchlist.stocks.all()
            return [{'symbol': stock.symbol, 'exchange': stock.exchange.code} for stock in stocks]
        except Watchlist.DoesNotExist:
            return []
