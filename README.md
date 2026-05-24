# 🚀 Crypto Analysis & Trading Alert Bot

A professional **AI-powered cryptocurrency trading analysis platform** built with Python Flask and Binance API. Features real-time candlestick charts, 15+ technical indicators, ML-based signal generation, and in-app alerts.

---

## 🖥️ Live Dashboard Preview

- Real-time BTC/USDT candlestick charts (1m, 3m, 10m, 30m, 1H, 4H, 1D, 1W)
- Live OHLCV data directly from Binance public API
- RSI, MACD, Bollinger Bands, SMA indicators
- Buy/Sell signal notifications (in-app bell + toast popup)
- Live market prices for 8 crypto pairs
- Portfolio tracker with live P&L
- Signal history with filters

---

## ⚙️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11, Flask, SQLAlchemy |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Charts | TradingView Lightweight Charts, ApexCharts |
| Market Data | Binance Public API |
| Indicators | `ta` library (RSI, MACD, BB, SMA, EMA, ATR, ADX...) |
| Auth | Flask-Login, Flask-WTF |
| Alerts | In-app notifications (Telegram optional) |

---

## 🚀 Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/umair479/https-github.com-umair479-Crypto-Analysis-Trading-Alert.git
cd https-github.com-umair479-Crypto-Analysis-Trading-Alert
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
pip install email-validator
```

### 4. Configure environment
```bash
copy .env.example .env
# Edit .env with your settings (Binance API keys optional for testnet)
```

### 5. Run the app
```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

---

## 📁 Project Structure

```
├── app.py                  # Flask application & API routes
├── trading_bot.py          # Trading bot with multi-indicator analysis
├── models.py               # SQLAlchemy database models
├── config.py               # Configuration (loads from .env)
├── ml_predictor.py         # ML price prediction (optional TensorFlow)
├── portfolio_manager.py    # Portfolio management logic
├── backtester.py           # Strategy backtesting engine
├── templates/
│   ├── base.html           # Base layout (sidebar, topbar, signal bell)
│   ├── dashboard.html      # Main trading dashboard
│   ├── signals.html        # Signal history & filters
│   ├── analytics.html      # Advanced charts & analytics
│   ├── portfolio.html      # Portfolio tracker
│   ├── alerts.html         # Price alerts management
│   ├── settings.html       # Bot & display settings
│   ├── login.html          # Authentication
│   └── register.html       # User registration
├── static/
│   ├── css/style.css       # Professional dark/light theme
│   └── js/script.js        # Global utilities & notifications
├── .env.example            # Environment variables template
└── requirements.txt        # Python dependencies
```

---

## 🔑 Environment Variables

Copy `.env.example` to `.env` and fill in:

```env
BINANCE_API_KEY=your_key        # Optional (testnet works without)
BINANCE_API_SECRET=your_secret
TELEGRAM_TOKEN=your_token       # Optional
TELEGRAM_CHAT_ID=your_chat_id
SECRET_KEY=your_flask_secret
```

> ⚠️ Never commit your `.env` file — it's in `.gitignore`

---

## 📊 Features

- ✅ **8 timeframes** — 1m, 3m, 10m, 30m, 1H, 4H, 1D, 1W
- ✅ **Live Binance data** — no API key required for charts
- ✅ **15+ indicators** — RSI, MACD, BB, SMA, EMA, ATR, ADX, Stoch, Williams%R, CCI
- ✅ **Signal bell** — pulsing notification icon + toast popup on new signals
- ✅ **Portfolio tracker** — add holdings, live P&L, allocation chart
- ✅ **Backtesting** — test RSI, SMA crossover, MACD strategies
- ✅ **Dark/Light theme** — toggle in topbar
- ✅ **Responsive** — works on mobile

---

## 👨‍💻 Author

**Umair** — Final Year Project  
GitHub: [@umair479](https://github.com/umair479)
