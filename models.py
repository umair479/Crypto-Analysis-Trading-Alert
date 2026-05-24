"""
Database models for storing trading data and signals
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """User authentication and profile"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    is_active = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    # Relationships
    portfolios = db.relationship('Portfolio', backref='user', lazy=True)
    alerts = db.relationship('Alert', backref='user', lazy=True)
    api_keys = db.relationship('APIKey', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'is_active': self.is_active,
            'is_admin': self.is_admin,
            'created_at': self.created_at,
            'last_login': self.last_login
        }


class APIKey(db.Model):
    """Store user API keys for different exchanges"""
    __tablename__ = 'api_keys'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    exchange = db.Column(db.String(50), nullable=False)  # 'binance', 'coinbase', etc.
    api_key = db.Column(db.String(256))
    api_secret = db.Column(db.String(256))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'exchange': self.exchange,
            'is_active': self.is_active,
            'created_at': self.created_at
        }


class Portfolio(db.Model):
    """User portfolio tracking"""
    __tablename__ = 'portfolios'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    total_value = db.Column(db.Float, default=0.0)
    total_invested = db.Column(db.Float, default=0.0)
    pnl_percentage = db.Column(db.Float, default=0.0)
    pnl_amount = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    holdings = db.relationship('Holding', backref='portfolio', lazy=True)
    transactions = db.relationship('Transaction', backref='portfolio', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'total_value': self.total_value,
            'total_invested': self.total_invested,
            'pnl_percentage': self.pnl_percentage,
            'pnl_amount': self.pnl_amount,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }


class Holding(db.Model):
    """Individual asset holdings in portfolio"""
    __tablename__ = 'holdings'

    id = db.Column(db.Integer, primary_key=True)
    portfolio_id = db.Column(db.Integer, db.ForeignKey('portfolios.id'), nullable=False)
    symbol = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    avg_price = db.Column(db.Float, nullable=False)
    current_price = db.Column(db.Float)
    total_value = db.Column(db.Float)
    pnl_percentage = db.Column(db.Float, default=0.0)
    pnl_amount = db.Column(db.Float, default=0.0)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'symbol': self.symbol,
            'quantity': self.quantity,
            'avg_price': self.avg_price,
            'current_price': self.current_price,
            'total_value': self.total_value,
            'pnl_percentage': self.pnl_percentage,
            'pnl_amount': self.pnl_amount,
            'last_updated': self.last_updated
        }


class Transaction(db.Model):
    """Portfolio transactions"""
    __tablename__ = 'transactions'

    id = db.Column(db.Integer, primary_key=True)
    portfolio_id = db.Column(db.Integer, db.ForeignKey('portfolios.id'), nullable=False)
    symbol = db.Column(db.String(20), nullable=False)
    transaction_type = db.Column(db.String(10), nullable=False)  # BUY, SELL
    quantity = db.Column(db.Float, nullable=False)
    price = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    fee = db.Column(db.Float, default=0.0)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)

    def to_dict(self):
        return {
            'id': self.id,
            'symbol': self.symbol,
            'transaction_type': self.transaction_type,
            'quantity': self.quantity,
            'price': self.price,
            'total_amount': self.total_amount,
            'fee': self.fee,
            'timestamp': self.timestamp,
            'notes': self.notes
        }


class Alert(db.Model):
    """Custom user alerts"""
    __tablename__ = 'alerts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    symbol = db.Column(db.String(20), nullable=False)
    alert_type = db.Column(db.String(50), nullable=False)  # price_above, price_below, rsi_overbought, etc.
    condition_value = db.Column(db.Float)
    message = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    triggered = db.Column(db.Boolean, default=False)
    triggered_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    notification_methods = db.Column(db.JSON)  # ['email', 'telegram', 'web']

    def to_dict(self):
        return {
            'id': self.id,
            'symbol': self.symbol,
            'alert_type': self.alert_type,
            'condition_value': self.condition_value,
            'message': self.message,
            'is_active': self.is_active,
            'triggered': self.triggered,
            'triggered_at': self.triggered_at,
            'created_at': self.created_at,
            'notification_methods': self.notification_methods
        }


class PriceOHLC(db.Model):
    """Store OHLC candlestick data"""
    __tablename__ = 'price_ohlc'

    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    symbol = db.Column(db.String(10), default='BTCUSDT')
    open_price = db.Column(db.Float)
    high_price = db.Column(db.Float)
    low_price = db.Column(db.Float)
    close_price = db.Column(db.Float)
    volume = db.Column(db.Float)

    def to_dict(self):
        return {
            'timestamp': self.timestamp,
            'open': self.open_price,
            'high': self.high_price,
            'low': self.low_price,
            'close': self.close_price,
            'volume': self.volume
        }


class TechnicalIndicator(db.Model):
    """Store technical indicators"""
    __tablename__ = 'technical_indicators'

    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    symbol = db.Column(db.String(10), default='BTCUSDT')
    sma = db.Column(db.Float)
    ema = db.Column(db.Float)
    rsi = db.Column(db.Float)
    macd = db.Column(db.Float)
    macd_signal = db.Column(db.Float)
    macd_diff = db.Column(db.Float)
    bb_high = db.Column(db.Float)
    bb_mid = db.Column(db.Float)
    bb_low = db.Column(db.Float)
    stoch_k = db.Column(db.Float)
    stoch_d = db.Column(db.Float)
    williams_r = db.Column(db.Float)
    cci = db.Column(db.Float)
    atr = db.Column(db.Float)
    adx = db.Column(db.Float)

    def to_dict(self):
        return {
            'timestamp': self.timestamp,
            'sma': self.sma,
            'ema': self.ema,
            'rsi': self.rsi,
            'macd': self.macd,
            'macd_signal': self.macd_signal,
            'macd_diff': self.macd_diff,
            'bb_high': self.bb_high,
            'bb_mid': self.bb_mid,
            'bb_low': self.bb_low,
            'stoch_k': self.stoch_k,
            'stoch_d': self.stoch_d,
            'williams_r': self.williams_r,
            'cci': self.cci,
            'atr': self.atr,
            'adx': self.adx
        }


class TradeSignal(db.Model):
    """Store trade signals"""
    __tablename__ = 'trade_signals'

    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    symbol = db.Column(db.String(10), default='BTCUSDT')
    signal_type = db.Column(db.String(10))  # BUY or SELL
    confidence = db.Column(db.Float, default=0.5)  # AI confidence score
    price = db.Column(db.Float)
    rsi = db.Column(db.Float)
    sma = db.Column(db.Float)
    description = db.Column(db.Text)
    telegram_sent = db.Column(db.Boolean, default=False)
    email_sent = db.Column(db.Boolean, default=False)
    strategy = db.Column(db.String(50))  # Strategy that generated the signal

    def to_dict(self):
        return {
            'timestamp': self.timestamp,
            'signal_type': self.signal_type,
            'confidence': self.confidence,
            'price': self.price,
            'rsi': self.rsi,
            'sma': self.sma,
            'description': self.description,
            'telegram_sent': self.telegram_sent,
            'email_sent': self.email_sent,
            'strategy': self.strategy
        }


class MLPrediction(db.Model):
    """Store ML model predictions"""
    __tablename__ = 'ml_predictions'

    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    symbol = db.Column(db.String(10), default='BTCUSDT')
    model_name = db.Column(db.String(50))
    prediction_type = db.Column(db.String(20))  # price, direction, volatility
    prediction_value = db.Column(db.Float)
    confidence = db.Column(db.Float)
    actual_value = db.Column(db.Float, nullable=True)  # Filled later
    accuracy = db.Column(db.Float, nullable=True)  # Calculated later
    features_used = db.Column(db.JSON)  # Features used for prediction

    def to_dict(self):
        return {
            'timestamp': self.timestamp,
            'model_name': self.model_name,
            'prediction_type': self.prediction_type,
            'prediction_value': self.prediction_value,
            'confidence': self.confidence,
            'actual_value': self.actual_value,
            'accuracy': self.accuracy,
            'features_used': self.features_used
        }


class BacktestResult(db.Model):
    """Store backtesting results"""
    __tablename__ = 'backtest_results'

    id = db.Column(db.Integer, primary_key=True)
    strategy_name = db.Column(db.String(100))
    symbol = db.Column(db.String(20))
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    initial_balance = db.Column(db.Float)
    final_balance = db.Column(db.Float)
    total_return = db.Column(db.Float)
    max_drawdown = db.Column(db.Float)
    win_rate = db.Column(db.Float)
    total_trades = db.Column(db.Integer)
    profitable_trades = db.Column(db.Integer)
    sharpe_ratio = db.Column(db.Float)
    parameters = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'strategy_name': self.strategy_name,
            'symbol': self.symbol,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'initial_balance': self.initial_balance,
            'final_balance': self.final_balance,
            'total_return': self.total_return,
            'max_drawdown': self.max_drawdown,
            'win_rate': self.win_rate,
            'total_trades': self.total_trades,
            'profitable_trades': self.profitable_trades,
            'sharpe_ratio': self.sharpe_ratio,
            'parameters': self.parameters,
            'created_at': self.created_at
        }


class BotStatus(db.Model):
    """Store bot status and statistics"""
    __tablename__ = 'bot_status'

    id = db.Column(db.Integer, primary_key=True)
    last_check = db.Column(db.DateTime, default=datetime.utcnow)
    total_signals = db.Column(db.Integer, default=0)
    buy_signals = db.Column(db.Integer, default=0)
    sell_signals = db.Column(db.Integer, default=0)
    last_price = db.Column(db.Float)
    last_rsi = db.Column(db.Float)
    last_sma = db.Column(db.Float)
    bot_running = db.Column(db.Boolean, default=False)
    active_users = db.Column(db.Integer, default=0)
    total_portfolios = db.Column(db.Integer, default=0)
    system_health = db.Column(db.String(20), default='healthy')  # healthy, warning, critical

    def to_dict(self):
        return {
            'last_check': self.last_check,
            'total_signals': self.total_signals,
            'buy_signals': self.buy_signals,
            'sell_signals': self.sell_signals,
            'last_price': self.last_price,
            'last_rsi': self.last_rsi,
            'last_sma': self.last_sma,
            'bot_running': self.bot_running,
            'active_users': self.active_users,
            'total_portfolios': self.total_portfolios,
            'system_health': self.system_health
        }


class NewsArticle(db.Model):
    """Store crypto news and sentiment analysis"""
    __tablename__ = 'news_articles'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500))
    content = db.Column(db.Text)
    source = db.Column(db.String(100))
    url = db.Column(db.String(1000))
    published_at = db.Column(db.DateTime)
    sentiment_score = db.Column(db.Float)  # -1 to 1
    relevance_score = db.Column(db.Float)  # 0 to 1
    symbols_mentioned = db.Column(db.JSON)  # List of crypto symbols
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'source': self.source,
            'url': self.url,
            'published_at': self.published_at,
            'sentiment_score': self.sentiment_score,
            'relevance_score': self.relevance_score,
            'symbols_mentioned': self.symbols_mentioned,
            'created_at': self.created_at
        }
