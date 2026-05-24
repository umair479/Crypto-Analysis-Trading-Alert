# 📁 Project Structure

```
Crypto Analysis Alert Bot(Binanace+Telegram)/
│
├── 📄 Core Application Files
│   ├── app.py                          # Flask web application
│   ├── trading_bot.py                  # Trading bot logic
│   ├── config.py                       # Configuration management
│   └── models.py                       # Database models
│
├── 🔧 Configuration Files
│   ├── .env.example                    # Environment variables template
│   ├── .env                           # Your configuration (DO NOT SHARE)
│   ├── .gitignore                      # Git ignore rules
│   ├── requirements.txt                # Python dependencies
│   └── config.py                       # App configuration
│
├── 📚 Documentation
│   ├── README.md                       # Complete documentation
│   ├── QUICKSTART.md                   # Quick start guide
│   ├── PROJECT_SUMMARY.md              # Project summary & improvements
│   └── FILE_STRUCTURE.md              # This file
│
├── 🚀 Launcher Scripts
│   ├── run_bot.bat                     # Windows launcher
│   └── run_bot.sh                      # Mac/Linux launcher
│
├── 🎨 Web Interface
│   ├── templates/                      # HTML templates
│   │   ├── base.html                  # Base template with navigation
│   │   ├── dashboard.html             # Main dashboard page
│   │   ├── signals.html               # Trading signals page
│   │   └── analytics.html             # Analytics page
│   │
│   └── static/                         # Static assets
│       ├── css/
│       │   └── style.css              # Main stylesheet
│       │
│       └── js/
│           └── script.js              # JavaScript utilities
│
├── 💾 Database & Logs
│   ├── crypto_bot.db                  # SQLite database (auto-created)
│   └── bot.log                        # Bot activity logs (auto-created)
│
└── 📦 Dependencies (installed via pip)
    └── See requirements.txt for details
```

## 📋 File Descriptions

### Application Files

**app.py** (450+ lines)
- Flask web application main file
- API endpoints for data retrieval
- Chart generation (Plotly)
- Database integration
- Background bot thread management

**trading_bot.py** (220+ lines)
- CryptoTradingBot class
- Binance API integration
- Technical indicator calculation
- Signal generation logic
- Telegram notification sending

**config.py** (50+ lines)
- Environment variable management
- Configuration loading
- Settings for trading and web app

**models.py** (150+ lines)
- SQLAlchemy ORM models
- PriceOHLC table
- TechnicalIndicator table
- TradeSignal table
- BotStatus table

### Web Templates

**templates/base.html**
- Base template with navigation bar
- Footer with branding
- Script and style includes
- Template inheritance structure

**templates/dashboard.html**
- Status cards (Price, RSI, SMA, etc.)
- Interactive charts
- Recent signals display
- Real-time data updates

**templates/signals.html**
- Signal history list
- Search and filter functionality
- Signal details display
- Telegram status badge

**templates/analytics.html**
- Advanced analytics charts
- Signal distribution analysis
- Volatility visualization
- RSI distribution

### Static Assets

**static/css/style.css** (500+ lines)
- Dark theme styling
- Responsive grid layouts
- Card and button styles
- Animation definitions
- Responsive media queries

**static/js/script.js** (200+ lines)
- Utility functions
- Number formatting
- Date/time handling
- Notification system
- Global helper functions

---

## 🔄 Data Flow

```
Binance API
    ↓
trading_bot.py (get_klines)
    ↓
add_indicators()
    ↓
check_signal()
    ↓
Database Storage ← → Web Interface
    ↓
Telegram Alert
```

## 🌐 Web Routes

| Route | Method | Purpose |
|-------|--------|---------|
| `/` | GET | Dashboard page |
| `/signals` | GET | Signals page |
| `/analytics` | GET | Analytics page |
| `/api/status` | GET | Current bot status |
| `/api/signals` | GET | Signals data (JSON) |
| `/api/chart/price` | GET | Price chart data |
| `/api/chart/indicators` | GET | Indicators chart data |
| `/api/chart/macd` | GET | MACD chart data |
| `/api/chart/signals-timeline` | GET | Signals timeline data |

---

## 💾 Database Tables

### price_ohlc
- id (Primary Key)
- timestamp (DateTime, Index)
- symbol (String)
- open_price (Float)
- high_price (Float)
- low_price (Float)
- close_price (Float)
- volume (Float)

### technical_indicators
- id (Primary Key)
- timestamp (DateTime, Index)
- symbol (String)
- sma (Float)
- rsi (Float)
- macd (Float)
- macd_signal (Float)
- macd_diff (Float)
- bb_high (Float)
- bb_mid (Float)
- bb_low (Float)

### trade_signals
- id (Primary Key)
- timestamp (DateTime, Index)
- symbol (String)
- signal_type (String) - 'BUY' or 'SELL'
- price (Float)
- rsi (Float)
- sma (Float)
- description (Text)
- telegram_sent (Boolean)

### bot_status
- id (Primary Key)
- last_check (DateTime)
- total_signals (Integer)
- buy_signals (Integer)
- sell_signals (Integer)
- last_price (Float)
- last_rsi (Float)
- last_sma (Float)
- bot_running (Boolean)

---

## 📦 Key Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| Flask | 2.3.3 | Web framework |
| SQLAlchemy | 2.0.20 | ORM |
| pandas | 2.0.3 | Data processing |
| plotly | 5.17.0 | Charts |
| ta | 0.10.2 | Technical analysis |
| binance-connector | 3.6.0 | Binance API |
| requests | 2.31.0 | HTTP client |
| python-dotenv | 1.0.0 | Environment vars |

---

## 🔐 Security Files

### .env (NEVER commit this!)
```
BINANCE_API_KEY=...
BINANCE_API_SECRET=...
TELEGRAM_TOKEN=...
TELEGRAM_CHAT_ID=...
TRADING_SYMBOL=...
TRADING_INTERVAL=...
FLASK_DEBUG=...
DATABASE_URL=...
```

### .gitignore
- Excludes .env file
- Excludes __pycache__
- Excludes venv/
- Excludes *.db
- Excludes *.log

---

## 📊 File Size Reference

| File | Lines | Size |
|------|-------|------|
| app.py | 450+ | ~18 KB |
| trading_bot.py | 220+ | ~8 KB |
| models.py | 150+ | ~6 KB |
| dashboard.html | 300+ | ~12 KB |
| style.css | 500+ | ~20 KB |
| README.md | 400+ | ~25 KB |

---

## 🔄 Runtime Files (Auto-created)

### crypto_bot.db
- SQLite database file
- Contains all historical data
- Auto-created on first run
- Can be safely deleted to reset data

### bot.log
- Application logs
- Useful for debugging
- Contains all activities
- Can be cleared without issues

### venv/ (Virtual Environment)
- Python packages directory
- Created by run scripts
- Can be safely deleted (will be recreated)

---

## 🎯 How Files Work Together

1. **User starts app.py**
   ↓
2. **Flask initializes database**
   ↓
3. **Trading bot starts in background thread**
   ↓
4. **Bot fetches data from Binance API**
   ↓
5. **Data stored in crypto_bot.db**
   ↓
6. **User accesses dashboard via browser**
   ↓
7. **App queries database & generates charts**
   ↓
8. **Charts displayed using Plotly**
   ↓
9. **User sees real-time trading data**

---

## 📝 Configuration Hierarchy

1. **Environment (.env)** - Highest priority
2. **Defaults in config.py** - Fallback values
3. **Flask app settings** - Application config

Example:
```python
API_KEY = os.getenv("BINANCE_API_KEY", "default_key")
# Uses .env first, falls back to "default_key"
```

---

## 🚀 Deployment Considerations

### Local Development
- Files stay in project directory
- Database: crypto_bot.db
- Logs: bot.log

### Production Deployment
- Use environment variables
- Database: PostgreSQL recommended
- Logs: Centralized logging system
- Use gunicorn + nginx

---

## 📚 File Organization Best Practices

✅ **Followed:**
- Separation of concerns
- Templates in templates/
- Static assets in static/
- Configuration in one file
- Models in separate file
- Logs in dedicated file

❌ **Not done (would add complexity):**
- Blueprints (not needed for this size)
- Multiple app instances
- Microservices architecture
- Complex caching layers

---

## 🔍 Finding Things

**Need to...**

- Change UI? → Check `templates/` and `static/css/style.css`
- Modify API? → Check `app.py`
- Change trading logic? → Check `trading_bot.py`
- Add configuration? → Check `config.py`
- Update database? → Check `models.py`
- Read documentation? → Check `README.md`
- Quick setup? → Check `QUICKSTART.md`

---

## 📦 Backup Strategy

### Important Files
- .env (configuration)
- crypto_bot.db (data)

### Optional Files
- bot.log (can be regenerated)
- venv/ (can be reinstalled)
- __pycache__/ (can be regenerated)

### Recommended Backup
```bash
# Backup important files
backup crypto_bot.db
backup .env
```

---

**Document Version: 1.0**  
**Last Updated: March 1, 2026**  
**Status: Complete**
