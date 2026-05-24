# 🆘 Troubleshooting Guide

Common issues and their solutions.

---

## 🔴 Bot Won't Start

### Issue: "ModuleNotFoundError: No module named 'flask'"

**Solution:**
```bash
# Install dependencies
pip install -r requirements.txt

# Or specific packages
pip install Flask Flask-SQLAlchemy pandas plotly ta binance-connector requests python-dotenv
```

### Issue: ".env file not found"

**Solution:**
```bash
# Copy the example file
copy .env.example .env              # Windows
cp .env.example .env                # Mac/Linux

# Edit with your credentials
notepad .env                        # Windows
nano .env                           # Mac/Linux
```

### Issue: "Python version not supported"

**Solution:**
- Check Python version: `python --version`
- Need Python 3.8+
- Download from: https://www.python.org/downloads/

---

## 🟡 Connection Issues

### Issue: "Cannot connect to Binance"

**Causes & Solutions:**

1. **No internet connection**
   - Check WiFi/ethernet
   - Test: `ping google.com`

2. **Wrong API keys**
   - Verify in `.env` file
   - Check spaces/special characters
   - Regenerate keys if unsure

3. **Testnet is down**
   - Check Binance status: https://www.binanceops.com/
   - Try again later

4. **Firewall blocking**
   - Check firewall settings
   - Add Python to firewall exceptions

**Test connection:**
```python
from binance.spot import Spot
client = Spot(api_key="key", api_secret="secret", base_url="https://testnet.binance.vision")
print(client.time())
```

---

## ⚠️ Dashboard Issues

### Issue: "Cannot access http://127.0.0.1:5000"

**Solutions:**

1. **Port already in use**
   ```bash
   # Windows - Find process using port 5000
   netstat -ano | findstr :5000
   # Kill the process
   taskkill /PID <PID> /F
   ```

2. **Firewall blocking**
   - Check Windows Defender firewall
   - Add Flask to allowed apps

3. **Flask not running**
   - Check terminal for errors
   - Run: `python app.py` directly
   - Look for error messages

### Issue: "Charts not loading / blank"

**Solutions:**

1. **Wait for data**
   - Bot needs 5+ minutes to collect data
   - Check bot is still running

2. **Browser cache**
   - Clear cache: Ctrl+Shift+Delete
   - Try incognito/private mode
   - Try different browser

3. **JavaScript error**
   - Open DevTools: F12
   - Check Console tab for errors
   - Try refreshing: Ctrl+R

### Issue: "Dashboard loads but no data visible"

**Solutions:**

1. **Check bot status**
   ```bash
   # View logs
   type bot.log              # Windows
   tail bot.log              # Mac/Linux
   ```

2. **Verify database**
   ```python
   sqlite3 crypto_bot.db ".tables"
   ```

3. **Reset everything**
   ```bash
   # Delete database
   del crypto_bot.db         # Windows
   rm crypto_bot.db          # Mac/Linux
   
   # Restart bot
   python app.py
   ```

---

## 📡 Telegram Issues

### Issue: "Telegram alerts not sending"

**Verify setup:**

1. **Wrong token**
   ```bash
   # Test token
   curl https://api.telegram.org/botYOUR_TOKEN/getMe
   # Should return your bot info
   ```

2. **Wrong chat ID**
   ```bash
   # Get updates
   curl https://api.telegram.org/botYOUR_TOKEN/getUpdates
   # Find "id" with "first_name" = your name
   ```

3. **Bot not started**
   - Go to Telegram
   - Find your bot (search by username)
   - Send /start message

4. **No internet in bot**
   - Check bot logs: `type bot.log`
   - Verify internet connection
   - Check firewall

**Test Telegram:**
```bash
curl -X POST https://api.telegram.org/botYOUR_TOKEN/sendMessage \
  -d chat_id=YOUR_CHAT_ID \
  -d text="Test message"
```

---

## 🗄️ Database Issues

### Issue: "Database is locked"

**Solution:**
```bash
# Stop all bot instances
# Power off if needed

# Delete database
del crypto_bot.db         # Windows
rm crypto_bot.db          # Mac/Linux

# Restart bot
python app.py
```

### Issue: "No data in database"

**Check:**
```bash
# View database tables
sqlite3 crypto_bot.db ".tables"

# Count records
sqlite3 crypto_bot.db "SELECT COUNT(*) FROM price_ohlc;"

# View recent data
sqlite3 crypto_bot.db "SELECT * FROM price_ohlc LIMIT 5;"
```

**Fix:**
- Wait 5+ minutes for data collection
- Check bot logs for errors
- Verify Binance connection

### Issue: "Corrupt database"

**Solution:**
```bash
# Backup first
copy crypto_bot.db crypto_bot.db.backup

# Delete and recreate
del crypto_bot.db
python app.py
```

---

## 🎨 UI/Display Issues

### Issue: "Charts look weird / distorted"

**Solutions:**

1. **Zoom level**
   - Reset zoom: Ctrl+0
   - Try different zoom levels

2. **Window resize**
   - Maximize window
   - Make window wider

3. **Browser issue**
   - Try different browser
   - Update browser to latest version

### Issue: "Buttons not responding"

**Solutions:**

1. **JavaScript disabled**
   - Check browser console: F12
   - Enable JavaScript in settings

2. **Network slow**
   - Check internet speed
   - Wait for page to load

3. **Cache issue**
   - Clear browser cache
   - Hard refresh: Ctrl+Shift+R

---

## 📝 Log Analysis

### Where are logs?
- **File**: `bot.log` in project directory
- **Terminal**: Console output while running

### Understanding log levels

```
INFO    - Normal operation (bot starting, signals, etc.)
WARNING - Minor issues (failed telegram send, API delay)
ERROR   - Serious issues (can't connect, calculation errors)
```

### Common log messages

```
✅ Binance client initialized
   → Connection working

⚠️ Exception: Rate limit exceeded
   → API called too frequently, wait before next call

❌ Error fetching klines
   → Problem getting price data, check connection

📣 ALERT: BUY Signal
   → Signal generated successfully

✅ Telegram alert sent!
   → Notification sent successfully
```

---

## 🔧 Performance Issues

### Issue: "App running slow"

**Solutions:**

1. **Check CPU/RAM**
   - Task Manager: Ctrl+Shift+Esc
   - End other programs
   - Restart if needed

2. **Database too large**
   ```bash
   # Delete old data (careful!)
   sqlite3 crypto_bot.db "DELETE FROM price_ohlc WHERE timestamp < datetime('now', '-30 days');"
   ```

3. **Too many API calls**
   - Increase `CHECK_INTERVAL` in `.env`
   - Example: 60 seconds → 120 seconds

### Issue: "High CPU usage"

**Solutions:**

1. **Check what's running**
   - Task Manager: Check Python.exe
   - Stop unnecessary services

2. **Adjust settings**
   ```env
   # Reduce API calls
   CHECK_INTERVAL=300    # 5 minutes instead of 60 seconds
   KLINES_LIMIT=50       # Get less data
   ```

---

## 🆘 Getting Help

### When stuck...

1. **Check logs first**
   ```bash
   type bot.log
   ```

2. **Check .env file**
   ```bash
   notepad .env
   ```

3. **Try to reproduce**
   - Do exact steps
   - Note what happens
   - Try on different device

4. **Check documentation**
   - README.md - Full guide
   - QUICKSTART.md - Quick setup
   - FILE_STRUCTURE.md - File organization

5. **Reset if desperate**
   ```bash
   # Delete virtual environment
   rmdir /s venv             # Windows
   rm -rf venv               # Mac/Linux
   
   # Delete database
   del crypto_bot.db         # Windows
   rm crypto_bot.db          # Mac/Linux
   
   # Start fresh
   python app.py
   ```

---

## 🐛 Debug Mode

### Enable debug logging

Edit `trading_bot.py`:
```python
logging.basicConfig(level=logging.DEBUG)  # More details
```

Or `.env`:
```env
FLASK_DEBUG=True
```

### Debug checklist

- [ ] python --version (3.8+?)
- [ ] pip list (all packages installed?)
- [ ] internet working?
- [ ] .env file exists?
- [ ] API keys correct?
- [ ] Telegram token correct?
- [ ] Binance testnet accessible?
- [ ] Port 5000 available?
- [ ] No other bot running?

---

## 📞 Quick Reference

| Problem | Quick Fix |
|---------|-----------|
| Module not found | `pip install -r requirements.txt` |
| Port in use | Change FLASK_PORT in .env |
| No .env | `copy .env.example .env` |
| Database locked | Delete crypto_bot.db |
| No signals | Wait 5+ minutes |
| Telegram not working | Check token and chat ID |
| Charts blank | Refresh page or wait for data |
| Bot won't start | Check bot.log for errors |
| Slow performance | Increase CHECK_INTERVAL |

---

## 📚 Useful Commands

```bash
# Check Python version
python --version

# List installed packages
pip list

# Install requirements
pip install -r requirements.txt

# View logs (Windows)
type bot.log

# Follow logs (Mac/Linux)
tail -f bot.log

# Start virtual environment (Windows)
venv\Scripts\activate

# Start virtual environment (Mac/Linux)
source venv/bin/activate

# Stop app
Ctrl+C

# Check port usage (Windows)
netstat -ano | findstr :5000

# Check port usage (Mac/Linux)
lsof -i :5000
```

---

## 💡 Pro Tips

1. **Keep terminal open** while testing
2. **Monitor bot.log** regularly
3. **Test on testnet** first always
4. **Backup your database** frequently
5. **Update dependencies** occasionally: `pip install --upgrade -r requirements.txt`
6. **Watch for API errors** in logs

---

## ✅ Verification Checklist

Before assuming something is broken:

- [ ] Is the bot still running? (Check terminal)
- [ ] Did you wait long enough? (Bot needs 5+ min to collect data)
- [ ] Is .env configured? (Check credentials)
- [ ] Is internet working? (Try browsing)
- [ ] Did you refresh? (Browser Ctrl+R)
- [ ] Any errors in logs? (Check bot.log)
- [ ] Did you try restarting? (Power off + on)

---

**Remember**: Most issues have simple solutions. Start with logs, check configuration, and try restarting.

Good luck! 🚀
