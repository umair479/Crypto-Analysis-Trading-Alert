"""
Configuration file for Advanced Crypto Trading Bot
Load credentials from environment variables for security
"""
import os
from dotenv import load_dotenv

# Load from .env file
load_dotenv()

# ==================== EXCHANGE API CREDENTIALS ====================

# Binance Credentials
BINANCE_API_KEY = os.getenv("BINANCE_API_KEY", "default_key")
BINANCE_API_SECRET = os.getenv("BINANCE_API_SECRET", "default_secret")
BINANCE_BASE_URL = os.getenv("BINANCE_BASE_URL", "https://testnet.binance.vision")
BINANCE_TESTNET = os.getenv("BINANCE_TESTNET", "True") == "True"

# Coinbase Pro (for multi-exchange support)
COINBASE_API_KEY = os.getenv("COINBASE_API_KEY", "")
COINBASE_API_SECRET = os.getenv("COINBASE_API_SECRET", "")
COINBASE_PASSPHRASE = os.getenv("COINBASE_PASSPHRASE", "")

# KuCoin (additional exchange)
KUCOIN_API_KEY = os.getenv("KUCOIN_API_KEY", "")
KUCOIN_API_SECRET = os.getenv("KUCOIN_API_SECRET", "")
KUCOIN_PASSPHRASE = os.getenv("KUCOIN_PASSPHRASE", "")

# ==================== NOTIFICATION SETTINGS ====================

# Telegram Bot Credentials
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "default_token")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "default_chat_id")

# Email Settings
MAIL_SERVER = os.getenv("MAIL_SERVER", "smtp.gmail.com")
MAIL_PORT = int(os.getenv("MAIL_PORT", "587"))
MAIL_USE_TLS = os.getenv("MAIL_USE_TLS", "True") == "True"
MAIL_USERNAME = os.getenv("MAIL_USERNAME", "")
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "")
MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER", "noreply@cryptobot.com")

# ==================== TRADING SETTINGS ====================

# Supported Symbols
SUPPORTED_SYMBOLS = [
    'BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'ADAUSDT', 'SOLUSDT',
    'DOTUSDT', 'DOGEUSDT', 'AVAXUSDT', 'LTCUSDT', 'LINKUSDT'
]

TRADING_SYMBOL = os.getenv("TRADING_SYMBOL", "BTCUSDT")
TRADING_INTERVAL = os.getenv("TRADING_INTERVAL", "5m")
KLINES_LIMIT = int(os.getenv("KLINES_LIMIT", "500"))
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "60"))  # seconds

# ==================== TECHNICAL INDICATORS ====================

# RSI Settings
RSI_WINDOW = int(os.getenv("RSI_WINDOW", "14"))
RSI_BUY_THRESHOLD = float(os.getenv("RSI_BUY_THRESHOLD", "30"))
RSI_SELL_THRESHOLD = float(os.getenv("RSI_SELL_THRESHOLD", "70"))

# Moving Averages
SMA_WINDOW = int(os.getenv("SMA_WINDOW", "20"))
EMA_WINDOW = int(os.getenv("EMA_WINDOW", "20"))

# Bollinger Bands
BB_WINDOW = int(os.getenv("BB_WINDOW", "20"))
BB_STD_DEV = float(os.getenv("BB_STD_DEV", "2"))

# MACD Settings
MACD_FAST = int(os.getenv("MACD_FAST", "12"))
MACD_SLOW = int(os.getenv("MACD_SLOW", "26"))
MACD_SIGNAL = int(os.getenv("MACD_SIGNAL", "9"))

# Stochastic Oscillator
STOCH_K = int(os.getenv("STOCH_K", "14"))
STOCH_D = int(os.getenv("STOCH_D", "3"))
STOCH_SMOOTH = int(os.getenv("STOCH_SMOOTH", "3"))

# Williams %R
WILLIAMS_R_PERIOD = int(os.getenv("WILLIAMS_R_PERIOD", "14"))

# Commodity Channel Index
CCI_PERIOD = int(os.getenv("CCI_PERIOD", "20"))

# Average True Range
ATR_PERIOD = int(os.getenv("ATR_PERIOD", "14"))

# ADX (Average Directional Index)
ADX_PERIOD = int(os.getenv("ADX_PERIOD", "14"))

# ==================== MACHINE LEARNING SETTINGS ====================

# ML Model Settings
ML_MODEL_PATH = os.getenv("ML_MODEL_PATH", "models/")
ML_FEATURES = [
    'rsi', 'sma', 'ema', 'macd', 'macd_signal', 'macd_diff',
    'bb_high', 'bb_mid', 'bb_low', 'stoch_k', 'stoch_d',
    'williams_r', 'cci', 'atr', 'adx', 'volume', 'price_change'
]

# Prediction Settings
PREDICTION_HORIZON = int(os.getenv("PREDICTION_HORIZON", "24"))  # hours
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.6"))

# ==================== RISK MANAGEMENT ====================

# Position Sizing
MAX_POSITION_SIZE = float(os.getenv("MAX_POSITION_SIZE", "0.1"))  # 10% of portfolio
STOP_LOSS_PERCENTAGE = float(os.getenv("STOP_LOSS_PERCENTAGE", "0.05"))  # 5%
TAKE_PROFIT_PERCENTAGE = float(os.getenv("TAKE_PROFIT_PERCENTAGE", "0.1"))  # 10%

# Risk Limits
MAX_DAILY_LOSS = float(os.getenv("MAX_DAILY_LOSS", "0.05"))  # 5% daily loss limit
MAX_TOTAL_LOSS = float(os.getenv("MAX_TOTAL_LOSS", "0.15"))  # 15% total loss limit

# ==================== WEB APPLICATION SETTINGS ====================

# Flask Settings
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "False") == "True"
FLASK_HOST = os.getenv("FLASK_HOST", "127.0.0.1")
FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

# Session Settings
SESSION_TYPE = os.getenv("SESSION_TYPE", "filesystem")
PERMANENT_SESSION_LIFETIME = int(os.getenv("PERMANENT_SESSION_LIFETIME", "3600"))  # 1 hour

# ==================== DATABASE SETTINGS ====================

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///crypto_bot.db")

# ==================== API SETTINGS ====================

# REST API Settings
API_VERSION = os.getenv("API_VERSION", "v1")
API_RATE_LIMIT = os.getenv("API_RATE_LIMIT", "100 per hour")

# CORS Settings
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")

# ==================== SCHEDULER SETTINGS ====================

# Background Tasks
NEWS_UPDATE_INTERVAL = int(os.getenv("NEWS_UPDATE_INTERVAL", "3600"))  # 1 hour
PORTFOLIO_UPDATE_INTERVAL = int(os.getenv("PORTFOLIO_UPDATE_INTERVAL", "300"))  # 5 minutes
ALERT_CHECK_INTERVAL = int(os.getenv("ALERT_CHECK_INTERVAL", "60"))  # 1 minute

# ==================== EXTERNAL APIs ====================

# News API
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")
CRYPTO_NEWS_SOURCES = [
    'coindesk', 'cointelegraph', 'cryptonews', 'bitcoinist',
    'ambcrypto', 'cryptodaily', 'bitcoinmagazine'
]

# Social Sentiment
TWITTER_API_KEY = os.getenv("TWITTER_API_KEY", "")
TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET", "")
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID", "")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET", "")

# ==================== LOGGING SETTINGS ====================

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "bot.log")
LOG_MAX_SIZE = int(os.getenv("LOG_MAX_SIZE", "10485760"))  # 10MB
LOG_BACKUP_COUNT = int(os.getenv("LOG_BACKUP_COUNT", "5"))

# ==================== SECURITY SETTINGS ====================

# Password Requirements
MIN_PASSWORD_LENGTH = int(os.getenv("MIN_PASSWORD_LENGTH", "8"))
PASSWORD_REQUIRE_UPPERCASE = os.getenv("PASSWORD_REQUIRE_UPPERCASE", "True") == "True"
PASSWORD_REQUIRE_LOWERCASE = os.getenv("PASSWORD_REQUIRE_LOWERCASE", "True") == "True"
PASSWORD_REQUIRE_NUMBERS = os.getenv("PASSWORD_REQUIRE_NUMBERS", "True") == "True"
PASSWORD_REQUIRE_SPECIAL = os.getenv("PASSWORD_REQUIRE_SPECIAL", "True") == "True"

# API Key Security
API_KEY_EXPIRY = int(os.getenv("API_KEY_EXPIRY", "31536000"))  # 1 year in seconds

# ==================== BACKTESTING SETTINGS ====================

BACKTEST_START_DATE = os.getenv("BACKTEST_START_DATE", "2023-01-01")
BACKTEST_END_DATE = os.getenv("BACKTEST_END_DATE", "2024-01-01")
BACKTEST_INITIAL_BALANCE = float(os.getenv("BACKTEST_INITIAL_BALANCE", "10000"))
BACKTEST_COMMISSION = float(os.getenv("BACKTEST_COMMISSION", "0.001"))  # 0.1%

# ==================== UI/UX SETTINGS ====================

THEME_DEFAULT = os.getenv("THEME_DEFAULT", "dark")
CHART_LIBRARY = os.getenv("CHART_LIBRARY", "plotly")  # plotly, chartjs, apexcharts
MOBILE_BREAKPOINT = int(os.getenv("MOBILE_BREAKPOINT", "768"))
TABLET_BREAKPOINT = int(os.getenv("TABLET_BREAKPOINT", "1024"))
