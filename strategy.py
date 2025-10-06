"""
Trend-Based Trading Strategy
Advanced trend-following strategy using multiple timeframes and indicators
"""

import logging
import random
import math
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class Signal:
    """Trading signal"""
    symbol: str
    action: str  # 'BUY' or 'SELL'
    entry_price: float
    stop_loss: float
    take_profit: float
    lot_size: float
    confidence: float
    timestamp: datetime
    trend_strength: float
    trend_direction: str

class TrendStrategy:
    """Advanced trend-following trading strategy"""
    
    def __init__(self, lot_size: float, stop_loss_pips: int, take_profit_pips: int, 
                 gold_lot_size: float = None, gold_stop_loss_pips: int = None, 
                 gold_take_profit_pips: int = None):
        self.lot_size = lot_size
        self.stop_loss_pips = stop_loss_pips
        self.take_profit_pips = take_profit_pips
        
        # Gold-specific settings
        self.gold_lot_size = gold_lot_size or lot_size
        self.gold_stop_loss_pips = gold_stop_loss_pips or stop_loss_pips
        self.gold_take_profit_pips = gold_take_profit_pips or take_profit_pips
        
        self.price_history = {}  # Store price history for trend analysis
        self.trend_data = {}  # Store trend analysis data
    
    def analyze(self, symbol: str, current_price: Dict[str, float]) -> Optional[Signal]:
        """
        Analyze market and generate trend-based trading signal
        Uses multiple indicators to identify strong trends
        """
        try:
            if not current_price:
                return None
            
            bid = current_price['bid']
            ask = current_price['ask']
            mid_price = (bid + ask) / 2
            
            # Update price history
            self._update_price_history(symbol, mid_price)
            
            # Analyze trend
            trend_analysis = self._analyze_trend(symbol)
            
            # Generate signal based on trend strength and direction
            if trend_analysis['strength'] > 0.6 and trend_analysis['direction'] != 'SIDEWAYS':
                action = 'BUY' if trend_analysis['direction'] == 'UPTREND' else 'SELL'
                entry_price = ask if action == 'BUY' else bid
                
                # Since we're only trading Gold, use main settings
                lot_size = self.lot_size
                stop_loss_pips = self.stop_loss_pips
                take_profit_pips = self.take_profit_pips
                
                # Calculate stop loss and take profit based on trend
                # Gold (XAU/USD) pip calculation: 1 pip = $0.10
                pip_multiplier = 0.1
                
                if action == 'BUY':
                    stop_loss = entry_price - (stop_loss_pips * pip_multiplier)
                    take_profit = entry_price + (take_profit_pips * pip_multiplier)
                else:
                    stop_loss = entry_price + (stop_loss_pips * pip_multiplier)
                    take_profit = entry_price - (take_profit_pips * pip_multiplier)
                
                confidence = trend_analysis['strength']
                
                signal = Signal(
                    symbol=symbol,
                    action=action,
                    entry_price=entry_price,
                    stop_loss=stop_loss,
                    take_profit=take_profit,
                    lot_size=lot_size,
                    confidence=confidence,
                    timestamp=datetime.now(),
                    trend_strength=trend_analysis['strength'],
                    trend_direction=trend_analysis['direction']
                )
                
                logger.info(f"Trend signal: {symbol} {action} at {entry_price:.5f} "
                           f"(trend: {trend_analysis['direction']}, strength: {confidence:.2f})")
                return signal
            
            return None
            
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
            return None
    
    def _update_price_history(self, symbol: str, current_price: float):
        """Update price history for trend analysis"""
        try:
            if symbol not in self.price_history:
                self.price_history[symbol] = []
            
            self.price_history[symbol].append({
                'price': current_price,
                'timestamp': datetime.now()
            })
            
            # Keep only last 50 prices for trend analysis
            if len(self.price_history[symbol]) > 50:
                self.price_history[symbol] = self.price_history[symbol][-50:]
                
        except Exception as e:
            logger.error(f"Error updating price history for {symbol}: {e}")
    
    def _analyze_trend(self, symbol: str) -> Dict[str, any]:
        """Analyze trend using multiple indicators"""
        try:
            if symbol not in self.price_history or len(self.price_history[symbol]) < 10:
                return {'direction': 'SIDEWAYS', 'strength': 0.0}
            
            prices = [p['price'] for p in self.price_history[symbol]]
            
            # Calculate multiple trend indicators
            sma_short = self._calculate_sma(prices, 5)
            sma_long = self._calculate_sma(prices, 20)
            ema_short = self._calculate_ema(prices, 8)
            ema_long = self._calculate_ema(prices, 21)
            
            # Price position relative to moving averages
            current_price = prices[-1]
            price_above_sma_short = current_price > sma_short
            price_above_sma_long = current_price > sma_long
            price_above_ema_short = current_price > ema_short
            price_above_ema_long = current_price > ema_long
            
            # Moving average alignment
            sma_bullish = sma_short > sma_long
            ema_bullish = ema_short > ema_long
            
            # Trend strength calculation
            trend_score = 0.0
            
            # Short-term trend indicators (40% weight)
            if price_above_sma_short:
                trend_score += 0.2
            if price_above_ema_short:
                trend_score += 0.2
            
            # Long-term trend indicators (40% weight)
            if price_above_sma_long:
                trend_score += 0.2
            if price_above_ema_long:
                trend_score += 0.2
            
            # Moving average alignment (20% weight)
            if sma_bullish:
                trend_score += 0.1
            if ema_bullish:
                trend_score += 0.1
            
            # Determine trend direction
            if trend_score >= 0.6:
                direction = 'UPTREND'
            elif trend_score <= 0.4:
                direction = 'DOWNTREND'
            else:
                direction = 'SIDEWAYS'
            
            # Calculate trend strength (0.0 to 1.0)
            strength = abs(trend_score - 0.5) * 2
            
            # Add some randomness for demo purposes
            strength += random.uniform(-0.1, 0.1)
            strength = max(0.0, min(1.0, strength))
            
            return {
                'direction': direction,
                'strength': strength,
                'trend_score': trend_score,
                'sma_short': sma_short,
                'sma_long': sma_long,
                'ema_short': ema_short,
                'ema_long': ema_long
            }
            
        except Exception as e:
            logger.error(f"Error analyzing trend for {symbol}: {e}")
            return {'direction': 'SIDEWAYS', 'strength': 0.0}
    
    def _calculate_sma(self, prices: List[float], period: int) -> float:
        """Calculate Simple Moving Average"""
        if len(prices) < period:
            return prices[-1] if prices else 0.0
        return sum(prices[-period:]) / period
    
    def _calculate_ema(self, prices: List[float], period: int) -> float:
        """Calculate Exponential Moving Average"""
        if len(prices) < period:
            return prices[-1] if prices else 0.0
        
        # Use simple SMA for first value
        if len(prices) == period:
            return sum(prices) / period
        
        # Calculate EMA
        multiplier = 2 / (period + 1)
        ema = prices[0]
        
        for price in prices[1:]:
            ema = (price * multiplier) + (ema * (1 - multiplier))
        
        return ema
    
    def should_exit(self, position: Dict, current_price: Dict[str, float]) -> Tuple[bool, str]:
        """
        Check if position should be exited based on trend changes
        Returns (should_exit, reason)
        """
        try:
            symbol = position.symbol
            position_type = position.type
            open_price = position.price_open
            
            if symbol not in current_price:
                return False, ""
            
            bid = current_price[symbol]['bid']
            ask = current_price[symbol]['ask']
            mid_price = (bid + ask) / 2
            
            # Check stop loss and take profit first
            if position_type == 1:  # BUY position
                if bid <= position.sl:  # Stop loss hit
                    return True, "Stop Loss"
                if bid >= position.tp:  # Take profit hit
                    return True, "Take Profit"
            else:  # SELL position
                if ask >= position.sl:  # Stop loss hit
                    return True, "Stop Loss"
                if ask <= position.tp:  # Take profit hit
                    return True, "Take Profit"
            
            # Check trend reversal
            trend_analysis = self._analyze_trend(symbol)
            
            # Exit if trend has reversed against our position
            if position_type == 1:  # BUY position
                if trend_analysis['direction'] == 'DOWNTREND' and trend_analysis['strength'] > 0.5:
                    return True, "Trend Reversal"
            else:  # SELL position
                if trend_analysis['direction'] == 'UPTREND' and trend_analysis['strength'] > 0.5:
                    return True, "Trend Reversal"
            
            # Exit if trend becomes sideways with low strength
            if trend_analysis['direction'] == 'SIDEWAYS' and trend_analysis['strength'] < 0.3:
                return True, "Trend Weakening"
            
            return False, ""
            
        except Exception as e:
            logger.error(f"Error checking exit for position: {e}")
            return False, ""
