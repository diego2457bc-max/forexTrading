# Gold Trading MVP
**Simple, Fast, Effective**

A minimal viable product for automated Gold (XAU/USD) trading with MetaTrader 5.

## 🚀 Features
- **MT5 Connection** - Direct connection to MetaTrader 5
- **Trend Strategy** - Advanced trend-following system
- **Multiple Indicators** - SMA, EMA, and trend analysis
- **Risk Management** - Professional position sizing and stop loss
- **Real-time Trading** - Live market execution
- **Smart Exits** - Trend reversal detection
- **Gold-Optimized** - Specifically tuned for XAU/USD volatility

## 📁 Project Structure
```
forex_mvp/
├── main.py              # Main trading loop
├── mt5_simple.py        # MT5 connection wrapper
├── strategy.py          # Simple trading strategy
├── config.py            # Configuration settings
├── requirements.txt     # Dependencies
└── README.md           # This file
```

## ⚡ Quick Start
1. Install dependencies: `pip install -r requirements.txt`
2. Configure MT5 settings in `config.py`
3. Run: `python main.py`

## 🎯 What This MVP Does
- Connects to MT5
- Analyzes XAU/USD (Gold) trends exclusively
- Uses multiple moving averages (SMA, EMA)
- Identifies strong trend directions
- Places trend-following trades on Gold
- Gold-optimized risk management (50 pip stops, 100 pip targets)
- Exits on trend reversals
- Manages risk with stop loss
- Logs all activities

## ⚙️ Configuration
- **Symbol**: XAU/USD (Gold) only
- **Lot Size**: 0.05 (5 micro lots)
- **Stop Loss**: 50 pips ($25.00 risk)
- **Take Profit**: 100 pips ($50.00 reward)
- **Risk/Reward**: 1:2 ratio
- **Max Trades**: 3 concurrent
- **Daily Risk**: $150 (0.075% of $100,000 account)
- **Trading Hours**: 8:00 AM - 5:00 PM GMT

## 💰 Risk Management
- **Per Trade Risk**: $25.00 (0.025% of account)
- **Per Trade Reward**: $50.00 (1:2 risk/reward)
- **Max Daily Risk**: $75.00 (0.075% of account)
- **Account Balance**: $100,000
- **Conservative Approach**: Professional risk management

**Simple. Fast. Effective.**
