# Quick Start Guide 🚀

Get your Crypto Trading Bot up and running in 5 minutes!

## Step 1: Setup Environment (2 minutes)

### Windows Users:
```bash
# Copy environment template
copy .env.example .env

# Open .env in notepad and add your credentials
notepad .env
```

### Mac/Linux Users:
```bash
# Copy environment template
cp .env.example .env

# Open .env in your editor
nano .env
```

## Step 2: Add Your Credentials (1 minute)

Update your `.env` file with:

```env
BINANCE_API_KEY=paste_your_binance_api_key
BINANCE_API_SECRET=paste_your_binance_api_secret
TELEGRAM_TOKEN=paste_your_telegram_bot_token
TELEGRAM_CHAT_ID=paste_your_telegram_chat_id
```

**Don't have these? Get them here:**
- Binance API: https://testnet.binance.vision/
- Telegram Bot: Message @BotFather on Telegram

## Step 3: Start the Bot (2 minutes)

### Option 1: Windows Users (Easiest)
```bash
# Double-click run_bot.bat
# Or run in terminal:
run_bot.bat
```

### Option 2: Mac/Linux Users
```bash
# Make script executable
chmod +x run_bot.sh

# Run the bot
./run_bot.sh
```

### Option 3: Manual (All Platforms)
```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate
# Activate it (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

## Step 4: Access the Dashboard

Once you see this in the terminal:
```
 * Running on http://127.0.0.1:5000
```

Open your browser and go to: **http://127.0.0.1:5000**

You should see:
- 📊 Dashboard with live price and indicators
- 📈 Chart showing price action
- 📡 Recent trading signals
- 📉 Technical indicators (RSI, SMA, MACD)

## What's Next?

### Monitor the Dashboard
- Watch real-time price updates
- See RSI and SMA indicators
- Check for trading signals

### Customize Settings
Edit `.env` to adjust:
- Trading pair: `TRADING_SYMBOL=BTCUSDT` → `ETHUSDT`
- Check interval: `CHECK_INTERVAL=60` → `30` (seconds)
- Signal sensitivity: Adjust `RSI_BUY_THRESHOLD` and `RSI_SELL_THRESHOLD`

### Check the Logs
View bot activity:
```bash
# Windows
type bot.log

# Mac/Linux
cat bot.log
```

### View All Signals
Visit: http://127.0.0.1:5000/signals

### Check Analytics
Visit: http://127.0.0.1:5000/analytics

## Troubleshooting

**Bot won't start?**
```bash
# Delete virtual environment and try again
rmdir /s venv  # Windows
rm -rf venv    # Mac/Linux

# Then run run_bot.bat or run_bot.sh again
```

**No signals generated?**
- Wait a few minutes for enough data
- Check RSI thresholds in `.env`
- See if market conditions match signal criteria

**Telegram alerts not working?**
- Verify token and chat ID in `.env`
- Message your bot on Telegram first
- Check internet connection

**Database errors?**
```bash
# Delete the database to reset
del crypto_bot.db  # Windows
rm crypto_bot.db   # Mac/Linux

# Restart the bot
```

## Key Dashboard Features

| Feature | URL | What It Shows |
|---------|-----|---------------|
| Dashboard | http://127.0.0.1:5000 | Live price, indicators, recent signals |
| Signals | http://127.0.0.1:5000/signals | All buy/sell signals with details |
| Analytics | http://127.0.0.1:5000/analytics | Performance metrics and charts |

## Important Notes

⚠️ **Safety First**
- Start with **testnet** (default)
- Test thoroughly before using real money
- Never share your `.env` file
- Keep backups of important data

✅ **Best Practices**
- Monitor the bot regularly
- Check logs for errors
- Adjust settings based on market conditions
- Keep the bot running continuously

⚠️ **Trading Disclaimer**
- Cryptocurrency trading has risks
- Past performance ≠ Future results
- Always do your own research
- Only trade what you can afford to lose

## Next Steps

1. ✅ Environment configured?
2. ✅ Web dashboard running?
3. ✅ Receiving Telegram alerts?
4. ✅ See signals being generated?

If all ✅, you're ready to go! 🚀

## Support

Having issues?
1. Check `bot.log` for errors
2. Review main `README.md` for detailed info
3. Verify `.env` configuration
4. Ensure internet connection

Happy Trading! 📈💰
