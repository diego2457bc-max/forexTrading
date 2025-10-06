"""
Forex Trading MVP - Main Trading Loop
Simple, effective automated trading system
"""

import asyncio
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List

from mt5_simple import SimpleMT5
from strategy import TrendStrategy
import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TradingMVP:
    """Simple Forex Trading MVP"""
    
    def __init__(self):
        self.mt5 = SimpleMT5(
            login=config.MT5_LOGIN,
            password=config.MT5_PASSWORD,
            server=config.MT5_SERVER
        )
        self.strategy = TrendStrategy(
            lot_size=config.LOT_SIZE,
            stop_loss_pips=config.STOP_LOSS_PIPS,
            take_profit_pips=config.TAKE_PROFIT_PIPS
        )
        self.active_trades = {}
        self.daily_pnl = 0.0
        self.is_running = False
    
    async def start(self):
        """Start the trading system"""
        logger.info("Starting Forex Trading MVP...")
        
        # Connect to MT5
        if not self.mt5.connect():
            logger.error("Failed to connect to MT5. Exiting.")
            return
        
        self.is_running = True
        logger.info("Trading MVP started successfully!")
        
        try:
            while self.is_running:
                await self.trading_loop()
                await asyncio.sleep(3)  # Wait 1 second between iterations
                
        except KeyboardInterrupt:
            logger.info("Trading stopped by user")
        except Exception as e:
            logger.error(f"Trading error: {e}")
        finally:
            await self.cleanup()
    
    async def trading_loop(self):
        """Main trading loop"""
        try:
            # Check if it's trading hours
            if not self.is_trading_hours():
                return
            
            # Get current market data
            market_data = await self.get_market_data()
            if not market_data:
                return
            # Check existing positions for exits
            await self.check_exits(market_data)
            # Check if we can open new positions
            if len(self.active_trades) < config.MAX_TRADES:
                await self.check_entries(market_data)                
            # Check risk limits
            if self.daily_pnl <= -config.DAILY_RISK_LIMIT:
                logger.warning("Daily risk limit reached. Stopping trading.")
                self.is_running = False
                
        except Exception as e:
            logger.error(f"Error in trading loop: {e}")
    
    async def get_market_data(self) -> Dict[str, Dict]:
        """Get current market data for all symbols"""
        market_data = {}
        
        for symbol in config.SYMBOLS:
            price_data = self.mt5.get_price(symbol)
            if price_data:
                market_data[symbol] = price_data
        
        return market_data
    
    async def check_entries(self, market_data: Dict[str, Dict]):
        """Check for new trading opportunities"""
        for symbol in config.SYMBOLS:
            if symbol not in market_data:
                continue
            
            # Generate signal
            signal = self.strategy.analyze(symbol, market_data[symbol])
            if not signal:
                continue
            
            # Place order
            trade_id = self.mt5.place_order(
                symbol=signal.symbol,
                action=signal.action,
                lot_size=signal.lot_size,
                stop_loss=signal.stop_loss,
                take_profit=signal.take_profit
            )
            
            if trade_id:
                self.active_trades[trade_id] = {
                    'symbol': signal.symbol,
                    'action': signal.action,
                    'entry_price': signal.entry_price,
                    'entry_time': datetime.now(),
                    'signal': signal
                }
                logger.info(f"Trade opened: {signal.symbol} {signal.action} (ID: {trade_id})")
    
    async def check_exits(self, market_data: Dict[str, Dict]):
        """Check existing positions for exit conditions"""
        positions = self.mt5.get_positions()
        
        for position in positions:
            ticket = position.ticket
            if ticket not in self.active_trades:
                continue
            
            # Check if should exit
            should_exit, reason = self.strategy.should_exit(position, market_data)
            
            if should_exit:
                # Close position
                if self.mt5.close_position(ticket):
                    trade_info = self.active_trades[ticket]
                    pnl = self.calculate_pnl(trade_info, position)
                    self.daily_pnl += pnl
                    
                    logger.info(f"Trade closed: {trade_info['symbol']} {trade_info['action']} "
                              f"(ID: {ticket}, Reason: {reason}, P&L: {pnl:.2f})")
                    
                    del self.active_trades[ticket]
    
    def calculate_pnl(self, trade_info: Dict, position) -> float:
        """Calculate P&L for a closed position"""
        try:
            entry_price = trade_info['entry_price']
            exit_price = position.price_current
            
            if trade_info['action'] == 'BUY':
                pnl = (exit_price - entry_price) * position.volume * 100000
            else:
                pnl = (entry_price - exit_price) * position.volume * 100000
            
            return pnl
        except Exception as e:
            logger.error(f"Error calculating P&L: {e}")
            return 0.0
    
    def is_trading_hours(self) -> bool:
        """Check if current time is within trading hours"""
        now = datetime.now()
        current_hour = now.hour
        
        return config.TRADING_START <= current_hour < config.TRADING_END
    
    async def cleanup(self):
        """Cleanup and close connections"""
        logger.info("Cleaning up...")
        
        # Close all active trades
        for ticket in list(self.active_trades.keys()):
            self.mt5.close_position(ticket)
            del self.active_trades[ticket]
        
        # Disconnect from MT5
        self.mt5.disconnect()
        
        logger.info("Cleanup completed")

async def main():
    """Main entry point"""
    trading_system = TradingMVP()
    await trading_system.start()

if __name__ == "__main__":
    # Set Windows event loop policy for asyncio
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Trading stopped by user")
    except Exception as e:
        print(f"Trading error: {e}")
    finally:
        # Clean up any remaining tasks
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                loop.stop()
        except:
            pass
