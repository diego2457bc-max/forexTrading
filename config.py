"""
Simple Configuration for Forex MVP
"""

# MT5 Connection Settings
MT5_LOGIN = 5040608729
MT5_PASSWORD = "NoI!S7Ym"
MT5_SERVER = "MetaQuotes-Demo"

# Trading Settings - Gold Only (XAU/USD)
SYMBOLS = ["XAUUSD"]

# Position Sizing - Professional Gold Trading Parameters
LOT_SIZE = 0.05  # 5 micro lots (0.05 standard lots)
# Risk per trade: $25 (0.05 lots × 50 pips × $0.10/pip)
# Account risk: 0.025% of $100,000 account

# Stop Loss - Gold Volatility Optimized
STOP_LOSS_PIPS = 50  # 50 pips = $5.00 risk per 0.01 lot
# For 0.05 lots: 50 pips = $25.00 risk
# Based on Gold's average daily range of 20-50 pips

# Take Profit - Professional Risk/Reward Ratio
TAKE_PROFIT_PIPS = 100  # 100 pips = $10.00 profit per 0.01 lot
# For 0.05 lots: 100 pips = $50.00 profit
# Risk/Reward Ratio: 1:2 (50 pips risk : 100 pips reward)

# Risk Management
MAX_TRADES = 30  # Professional diversification
DAILY_RISK_LIMIT = 15000  # USD (3 trades × $50 max risk)

# Trading Hours (GMT)
TRADING_START = 8  # 8:00 AM
TRADING_END = 17   # 5:00 PM
