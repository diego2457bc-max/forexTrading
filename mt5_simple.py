"""
Simple MT5 Connection Wrapper
Minimal interface for MetaTrader 5 operations
"""

import MetaTrader5 as mt5
import logging
from datetime import datetime
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class SimpleMT5:
    """Simple MT5 connection and trading operations"""
    
    def __init__(self, login: int, password: str, server: str):
        self.login = login
        self.password = password
        self.server = server
        self.connected = False
    
    def connect(self) -> bool:
        """Connect to MT5"""
        try:
            if not mt5.initialize():
                logger.error("MT5 initialization failed")
                return False
            
            if not mt5.login(self.login, self.password, self.server):
                logger.error(f"MT5 login failed: {mt5.last_error()}")
                return False
            
            self.connected = True
            logger.info("Connected to MT5 successfully")
            return True
            
        except Exception as e:
            logger.error(f"MT5 connection error: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from MT5"""
        if self.connected:
            mt5.shutdown()
            self.connected = False
            logger.info("Disconnected from MT5")
    
    def get_price(self, symbol: str) -> Optional[Dict[str, float]]:
        """Get current bid/ask price"""
        try:
            mt5.symbol_select(symbol, True)
            tick = mt5.symbol_info_tick(symbol)

            if tick is None:
                return None
            
            return {
                'bid': tick.bid,
                'ask': tick.ask,
                'time': datetime.fromtimestamp(tick.time)
            }
        except Exception as e:
            logger.error(f"Error getting price for {symbol}: {e}")
            return None
    
    def place_order(self, symbol: str, action: str, lot_size: float, 
                   stop_loss: float = 0, take_profit: float = 0) -> Optional[int]:
        """Place a market order"""
        try:
            if not self.connected:
                logger.error("Not connected to MT5")
                return None
            
            # Get symbol info
            symbol_info = mt5.symbol_info(symbol)
            if symbol_info is None:
                logger.error(f"Symbol {symbol} not found")
                return None
            
            # Determine order type and price
            if action.upper() == 'BUY':
                order_type = mt5.ORDER_TYPE_BUY
                price = symbol_info.ask
            else:
                order_type = mt5.ORDER_TYPE_SELL
                price = symbol_info.bid
            
            # Create order request
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": lot_size,
                "type": order_type,
                "price": price,
                "deviation": 20,
                "magic": 12345,
                "comment": "MVP Trade",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_FOK,
            }
            
            # Add stop loss and take profit if specified
            if stop_loss > 0:
                request["sl"] = stop_loss
            if take_profit > 0:
                request["tp"] = take_profit
            
            # Send order
            result = mt5.order_send(request)
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"Order failed: {result.retcode} - {result.comment}")
                return None
            
            logger.info(f"Order placed successfully: {result.order}")
            return result.order
            
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return None
    
    def close_position(self, ticket: int) -> bool:
        """Close a position by ticket"""
        try:
            positions = mt5.positions_get(ticket=ticket)
            if not positions:
                logger.error(f"Position {ticket} not found")
                return False
            
            position = positions[0]
            
            # Determine close order type
            if position.type == mt5.ORDER_TYPE_BUY:
                close_type = mt5.ORDER_TYPE_SELL
                price = mt5.symbol_info_tick(position.symbol).bid
            else:
                close_type = mt5.ORDER_TYPE_BUY
                price = mt5.symbol_info_tick(position.symbol).ask
            
            # Create close request
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": position.symbol,
                "volume": position.volume,
                "type": close_type,
                "position": ticket,
                "price": price,
                "deviation": 20,
                "magic": 12345,
                "comment": "Close MVP Trade",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_FOK,
            }
            
            # Send close order
            result = mt5.order_send(request)
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"Close order failed: {result.retcode}")
                return False
            
            logger.info(f"Position {ticket} closed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error closing position {ticket}: {e}")
            return False
    
    def get_positions(self) -> list:
        """Get all open positions"""
        try:
            positions = mt5.positions_get()
            return positions if positions else []
        except Exception as e:
            logger.error(f"Error getting positions: {e}")
            return []
