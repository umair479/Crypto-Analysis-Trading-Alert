# 🤖 Crypto Trading Analysis Alert Bot

A sophisticated cryptocurrency trading bot with real-time analysis, technical indicators, and an interactive web dashboard. Automatically monitors Bitcoin (BTCUSDT) on Binance, generates trade signals using RSI and SMA indicators, and sends alerts via Telegram.

---

## ✨ Features

### 🎯 Core Features
- **Real-time Price Monitoring**: Continuous monitoring of BTCUSDT price on Binance testnet
- **Technical Indicators**:
  - RSI (Relative Strength Index) with customizable thresholds
  - SMA (Simple Moving Average)
  - Bollinger Bands
  - MACD (Moving Average Convergence Divergence)
- **Intelligent Signal Generation**: Automatic buy/sell signals based on multiple indicators
- **Telegram Alerts**: Instant notifications for trading signals
- **Database Storage**: Keep historical data for analysis and backtesting

### 📊 Web Dashboard Features
- **Interactive Charts**: Candlestick, price action, and technical indicator visualizations
- **Real-time Status**: Live price, RSI, and SMA values
- **Signal History**: View all generated signals with details
- **Advanced Analytics**: Performance metrics and signal distribution analysis
- **Mobile Responsive**: Works seamlessly on desktop, tablet, and mobile devices
- **Dark Theme**: Easy on the eyes with a professional dark interface

### 🔒 Security Features
- Environment variable-based configuration
- No hardcoded credentials
- Safe API key management
- Comprehensive error handling and logging

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Binance account (testnet recommended for testing)
- Telegram bot token
- pip (Python package manager)

### Installation

#### 1. Clone or Extract the Project
```bash
cd "d:\my learning\projects\Crypto Analysis Alert Bot(Binanace+Telegram)"
```

#### 2. Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Configure Environment Variables
```bash
# Copy the example environment file
copy .env.example .env

# Edit .env with your credentials
# You can use any text editor (Notepad, VS Code, etc.)
```

**Required Configuration:**
```
BINANCE_API_KEY=your_api_key
BINANCE_API_SECRET=your_api_secret
TELEGRAM_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

#### 5. Initialize Database
```bash
python app.py
```

The database will be automatically created on first run.

---

## 📖 Usage

### Starting the Bot

#### Option 1: Run Web Interface Only (Recommended)
```bash
python app.py
```
Then open your browser and navigate to: `http://127.0.0.1:5000`

#### Option 2: Run Bot with CLI Output
```bash
python trading_bot.py
```

### Web Dashboard Access
- **Dashboard**: `http://127.0.0.1:5000/`
  - View real-time price, RSI, SMA
  - See recent signals
  - Interactive charts with 4H, 12H, 24H, 3D views
  
- **Signals**: `http://127.0.0.1:5000/signals`
  - Complete history of all trade signals
  - Filter by signal type
  - Search functionality
  
- **Analytics**: `http://127.0.0.1:5000/analytics`
  - Advanced performance metrics
  - Signal distribution analysis
  - Technical indicator statistics

---

## ⚙️ Configuration

### Trading Settings
Edit your `.env` file to customize:

```env
# Symbol to trade (default: BTCUSDT)
TRADING_SYMBOL=BTCUSDT

# Interval for candles (default: 5m)
# Options: 1m, 5m, 15m, 30m, 1h, 4h, 1d, etc.
TRADING_INTERVAL=5m

# Number of candles to fetch (default: 100)
KLINES_LIMIT=100

# Check interval in seconds (default: 60)
CHECK_INTERVAL=60
```

### Technical Indicators Configuration
```env
# RSI indicator window (default: 14)
RSI_WINDOW=14

# SMA indicator window (default: 20)
SMA_WINDOW=20

# Buy signal threshold for RSI (default: 40)
RSI_BUY_THRESHOLD=40

# Sell signal threshold for RSI (default: 60)
RSI_SELL_THRESHOLD=60
```

### Flask Settings
```env
# Enable debug mode (default: False)
FLASK_DEBUG=False

# Server host (default: 127.0.0.1)
FLASK_HOST=127.0.0.1

# Server port (default: 5000)
FLASK_PORT=5000
```

---

## 🔧 API Keys Setup

### Binance API
1. Go to [Binance Testnet](https://testnet.binance.vision/)
2. Create a new API Key
3. Copy the API Key and Secret
4. Add to your `.env` file

### Telegram Bot
1. Open Telegram and search for `@BotFather`
2. Create a new bot: `/newbot`
3. Get your bot token
4. Get your Chat ID: Send a message to your bot, then:
   ```
   https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates
   ```
5. Add to your `.env` file

---

## 📊 Signal Logic

### Buy Signal
Triggered when:
- RSI < 40 (Oversold condition)
- Price > SMA (Price above trend)

### Sell Signal
Triggered when:
- RSI > 60 (Overbought condition)
- Price < SMA (Price below trend)

These are conservative settings to reduce false signals.

---

## 📁 Project Structure

```
Crypto Analysis Alert Bot/
├── app.py                          # Flask web application
├── trading_bot.py                  # Core bot logic
├── config.py                       # Configuration management
├── models.py                       # Database models
├── requirements.txt                # Python dependencies
├── .env.example                    # Example environment file
├── .env                           # Your configuration (DO NOT SHARE)
├── bot.log                        # Bot activity logs
├── crypto_bot.db                  # SQLite database
│
├── templates/                      # HTML templates
│   ├── base.html                  # Base template
│   ├── dashboard.html             # Main dashboard
│   ├── signals.html               # Signals history
│   └── analytics.html             # Analytics page
│
└── static/                         # Static files
    ├── css/
    │   └── style.css              # Main stylesheet
    └── js/
        └── script.js              # JavaScript utilities
```

---

## 🐛 Troubleshooting

### Issue: "Module not found" error
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: "Cannot connect to Binance"
**Solution**: 
- Check internet connection
- Verify API keys are correct
- Ensure Binance testnet is accessible

### Issue: "No signals being generated"
**Solution**:
- Check if RSI thresholds are appropriate for current market
- Verify SMA calculation is correct
- Check bot logs: `type bot.log`
- Adjust thresholds in `.env` file

### Issue: "Telegram alerts not sending"
**Solution**:
- Verify bot token is correct
- Check chat ID is correct
- Ensure bot has permission to send messages
- Check internet connection

### Issue: Database locked error
**Solution**:
- Close other instances of the app
- Delete `crypto_bot.db` to reset database
- Restart the application

---

## 📈 Performance Tips

1. **Optimize Check Interval**: Balance between responsiveness and API rate limits
2. **Adjust Indicators**: Fine-tune RSI thresholds based on market conditions
3. **Monitor Logs**: Keep an eye on `bot.log` for optimization opportunities
4. **Regular Backups**: Export your database regularly

---

## 🔐 Security Best Practices

1. **Never commit `.env` file**: Add to `.gitignore`
2. **Use testnet first**: Always test with testnet before going live
3. **Rotate API keys**: Regularly update your Binance API keys
4. **Limit permissions**: Use read-only API keys where possible
5. **Monitor logs**: Check `bot.log` regularly for suspicious activity

---

## 📝 Logs

The bot maintains detailed logs in `bot.log`:
```
2026-03-01 10:30:45 - INFO - 🤖 Starting bot for BTCUSDT (5m)
2026-03-01 10:31:00 - INFO - 📊 Price: $43,250.50 | RSI: 35.42 | SMA: $43,100.00
2026-03-01 10:31:05 - INFO - 🚨 ALERT: BUY
2026-03-01 10:31:06 - INFO - ✅ Telegram alert sent!
```

---

## 🛠️ Customization

### Change Trading Pair
```env
TRADING_SYMBOL=ETHUSDT  # For Ethereum
TRADING_SYMBOL=BNBUSDT  # For Binance Coin
```

### Adjust Sensitivity
```env
# More sensitive (more signals)
RSI_BUY_THRESHOLD=50
RSI_SELL_THRESHOLD=50

# Less sensitive (fewer signals)
RSI_BUY_THRESHOLD=30
RSI_SELL_THRESHOLD=70
```

### Add Custom Indicators
Edit `trading_bot.py` and add indicators in the `add_indicators()` method:
```python
def add_indicators(self, df):
    # ... existing code ...
    df["YOUR_INDICATOR"] = your_indicator_calculation(df)
    return df
```

---

## 📊 Technical Architecture

### Bot Flow
```
Get OHLC Data → Add Indicators → Check Signals → Send Alerts
     ↓              ↓                  ↓              ↓
 Binance API   SMA, RSI,         Buy/Sell        Telegram
              MACD, BB            Logic            API
```

### Web Architecture
```
User Request → Flask App → Database Query → Plotly Charts → Browser
                    ↓
              Trading Bot (Background Thread)
                    ↓
              Stores Data → Charts Display
```

---

## 🧪 Testing

### Test API Connection
```python
python -c "from binance.spot import Spot; print('✅ Binance connection working')"
```

### Test Telegram
```python
python -c "from trading_bot import CryptoTradingBot; bot = CryptoTradingBot(); bot.send_telegram('Test message')"
```

### Test Web Interface
1. Start the app: `python app.py`
2. Open: `http://127.0.0.1:5000`
3. Check if dashboard loads without errors

---

## 📚 Learning Resources

- [Binance API Documentation](https://binance-docs.github.io/apidocs/)
- [Technical Analysis Library (TA)](https://github.com/bukosabino/ta)
- [Plotly Documentation](https://plotly.com/python/)
- [Flask Documentation](https://flask.palletsprojects.com/)

---

## 🤝 Contributing

To improve this project:

1. **Report Bugs**: Create detailed issue reports
2. **Suggest Features**: Share your ideas for improvements
3. **Optimize Code**: Submit pull requests with enhancements
4. **Share Configs**: Share configurations that work well

---

## 📄 License

This project is open-source and free to use for personal and educational purposes.

**Disclaimer**: This bot is for educational purposes only. Trading cryptocurrencies carries risks. Always do your own research and test thoroughly on testnet before using on mainnet. The developers are not responsible for any financial losses.

---

## ❓ FAQ

**Q: Is this suitable for production trading?**
A: Start with testnet and small amounts. Always monitor the bot regularly.

**Q: How often does it check for signals?**
A: By default every 60 seconds. Adjust `CHECK_INTERVAL` in `.env`.

**Q: Can I trade multiple pairs?**
A: Currently supports one pair at a time. You can run multiple instances for different pairs.

**Q: What's the minimum investment?**
A: On Binance testnet, you get virtual funds. For production, it depends on your exchange's minimums.

**Q: How do I stop the bot?**
A: Press `Ctrl+C` in the terminal running the bot.

---

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the logs in `bot.log`
3. Verify your configuration in `.env`
4. Test on testnet first

---

## 🎯 Roadmap

Future features:
- [ ] Support for multiple trading pairs
- [ ] Advanced machine learning signals
- [ ] Backtesting system
- [ ] Portfolio tracking
- [ ] Mobile app
- [ ] Docker deployment
- [ ] Cloud hosting guides

---

**Happy Trading! 🚀📈**

*Last Updated: March 1, 2026*
*Version: 1.0.0*
#   h t t p s - g i t h u b . c o m - u m a i r 4 7 9 - C r y p t o - A n a l y s i s - T r a d i n g - A l e r t  
 