"""
Advanced Flask Web Application for Crypto Trading Bot
Features: User Authentication, ML Predictions, Portfolio Management, Backtesting
"""
import os
import sys
from datetime import datetime, timedelta
import threading
import json
import logging
import secrets

# Flask and extensions
from flask import Flask, render_template, jsonify, request, redirect, url_for, flash, session
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from flask_wtf import FlaskForm
from flask_migrate import Migrate
from flask_cors import CORS
from flask_mail import Mail, Message
from wtforms import StringField, PasswordField, BooleanField, SubmitField, FloatField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError

# Data and analysis
import pandas as pd
try:
    import ta
    TA_AVAILABLE = True
except ImportError:
    TA_AVAILABLE = False
    print("Warning: ta library not available.")

try:
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    print("Warning: Plotly not available. Charts will be disabled.")

# Database and models
from config import *
from models import db, User, APIKey, Portfolio, Holding, Transaction, Alert, PriceOHLC, TechnicalIndicator, TradeSignal, MLPrediction, BacktestResult, BotStatus, NewsArticle

# Conditional imports for optional modules
try:
    from trading_bot import CryptoTradingBot
    TRADING_BOT_AVAILABLE = True
except ImportError:
    CryptoTradingBot = None
    TRADING_BOT_AVAILABLE = False
    print("Warning: Trading bot not available. Trading features will be disabled.")

try:
    from ml_predictor import CryptoPredictor
    ML_AVAILABLE = True
except ImportError:
    CryptoPredictor = None
    ML_AVAILABLE = False
    print("Warning: ML predictor not available. ML features will be disabled.")

try:
    from portfolio_manager import PortfolioManager
    PORTFOLIO_AVAILABLE = True
except ImportError:
    PortfolioManager = None
    PORTFOLIO_AVAILABLE = False
    print("Warning: Portfolio manager not available. Portfolio features will be disabled.")

try:
    from backtester import Backtester
    BACKTEST_AVAILABLE = True
except ImportError:
    Backtester = None
    BACKTEST_AVAILABLE = False
    print("Warning: Backtester not available. Backtesting features will be disabled.")

# Configure console encoding for unicode support
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# Setup Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SESSION_TYPE'] = SESSION_TYPE
app.config['PERMANENT_SESSION_LIFETIME'] = PERMANENT_SESSION_LIFETIME

# Email configuration
app.config['MAIL_SERVER'] = MAIL_SERVER
app.config['MAIL_PORT'] = MAIL_PORT
app.config['MAIL_USE_TLS'] = MAIL_USE_TLS
app.config['MAIL_USERNAME'] = MAIL_USERNAME
app.config['MAIL_PASSWORD'] = MAIL_PASSWORD
app.config['MAIL_DEFAULT_SENDER'] = MAIL_DEFAULT_SENDER

# Initialize extensions
db.init_app(app)
migrate = Migrate(app, db)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
CORS(app)
mail = Mail(app)

# Global instances (conditional)
bot_instance = None
bot_thread = None
predictor = CryptoPredictor() if ML_AVAILABLE else None
portfolio_manager = PortfolioManager() if PORTFOLIO_AVAILABLE else None
backtester = Backtester() if BACKTEST_AVAILABLE else None

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# WTForms
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8)])
    password2 = PasswordField('Repeat Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already taken.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered.')

class PortfolioForm(FlaskForm):
    name = StringField('Portfolio Name', validators=[DataRequired()])
    description = StringField('Description')
    submit = SubmitField('Create Portfolio')

class TradeForm(FlaskForm):
    symbol = SelectField('Symbol', choices=[(s, s) for s in SUPPORTED_SYMBOLS], validators=[DataRequired()])
    side = SelectField('Side', choices=[('BUY', 'Buy'), ('SELL', 'Sell')], validators=[DataRequired()])
    quantity = FloatField('Quantity', validators=[DataRequired()])
    submit = SubmitField('Execute Trade')

class AlertForm(FlaskForm):
    symbol = SelectField('Symbol', choices=[(s, s) for s in SUPPORTED_SYMBOLS], validators=[DataRequired()])
    alert_type = SelectField('Alert Type', choices=[
        ('price_above', 'Price Above'),
        ('price_below', 'Price Below'),
        ('rsi_overbought', 'RSI Overbought'),
        ('rsi_oversold', 'RSI Oversold')
    ], validators=[DataRequired()])
    condition_value = FloatField('Value', validators=[DataRequired()])
    message = StringField('Message')
    submit = SubmitField('Create Alert')


def init_db():
    """Initialize database and seed with historical data if empty"""
    with app.app_context():
        db.create_all()
        logger.info("Database initialized")
        _seed_historical_data()


def _seed_historical_data():
    """Seed DB with real Binance klines on first run so charts work immediately"""
    try:
        count = PriceOHLC.query.count()
        if count > 0:
            logger.info(f"DB already has {count} price records, skipping seed")
            return

        logger.info("Seeding historical data from Binance...")
        import requests as _req
        url = "https://api.binance.com/api/v3/klines"
        params = {"symbol": "BTCUSDT", "interval": "5m", "limit": 500}
        resp = _req.get(url, params=params, timeout=15)
        if resp.status_code != 200:
            logger.warning("Could not fetch seed data from Binance")
            return

        klines = resp.json()
        import ta as _ta
        import pandas as _pd

        df = _pd.DataFrame(klines, columns=[
            "time","open","high","low","close","volume",
            "close_time","quote_vol","trades","taker_buy_base","taker_buy_quote","ignore"
        ])
        df["time"] = _pd.to_datetime(df["time"], unit="ms")
        df.set_index("time", inplace=True)
        for col in ["open","high","low","close","volume"]:
            df[col] = df[col].astype(float)

        # Add indicators
        df["SMA"]  = _ta.trend.sma_indicator(df["close"], window=20)
        df["EMA"]  = _ta.trend.ema_indicator(df["close"], window=20)
        df["RSI"]  = _ta.momentum.RSIIndicator(df["close"], window=14).rsi()
        macd_obj   = _ta.trend.MACD(df["close"])
        df["MACD"] = macd_obj.macd()
        df["MACD_Signal"] = macd_obj.macd_signal()
        df["MACD_Diff"]   = macd_obj.macd_diff()
        bb = _ta.volatility.BollingerBands(df["close"])
        df["BB_High"] = bb.bollinger_hband()
        df["BB_Mid"]  = bb.bollinger_mavg()
        df["BB_Low"]  = bb.bollinger_lband()

        records_added = 0
        for ts, row in df.iterrows():
            p = PriceOHLC(
                timestamp=ts, symbol="BTCUSDT",
                open_price=row["open"], high_price=row["high"],
                low_price=row["low"], close_price=row["close"],
                volume=row["volume"]
            )
            db.session.add(p)

            if not _pd.isna(row.get("RSI", float("nan"))):
                ind = TechnicalIndicator(
                    timestamp=ts, symbol="BTCUSDT",
                    sma=row.get("SMA"), ema=row.get("EMA"),
                    rsi=row.get("RSI"),
                    macd=row.get("MACD"), macd_signal=row.get("MACD_Signal"),
                    macd_diff=row.get("MACD_Diff"),
                    bb_high=row.get("BB_High"), bb_mid=row.get("BB_Mid"),
                    bb_low=row.get("BB_Low")
                )
                db.session.add(ind)
            records_added += 1

        db.session.commit()
        logger.info(f"✅ Seeded {records_added} historical candles")

        # Create initial bot status
        status = BotStatus.query.first()
        if not status:
            last = df.iloc[-1]
            status = BotStatus(
                last_price=last["close"],
                last_rsi=last.get("RSI"),
                last_sma=last.get("SMA"),
                bot_running=True,
                total_signals=0, buy_signals=0, sell_signals=0
            )
            db.session.add(status)
            db.session.commit()
            logger.info("✅ Bot status initialized")

    except Exception as e:
        logger.error(f"❌ Seed error: {e}")
        try:
            db.session.rollback()
        except Exception:
            pass


def start_bot_thread():
    """Start trading bot in background thread"""
    global bot_instance, bot_thread
    
    try:
        bot_instance = CryptoTradingBot()
        bot_thread = threading.Thread(target=run_bot_with_db_storage, daemon=True)
        bot_thread.start()
        logger.info("Bot thread started")
    except Exception as e:
        logger.error(f"❌ Failed to start bot: {e}")


def run_bot_with_db_storage():
    """Run bot and store data in database"""
    from trading_bot import CryptoTradingBot
    import time
    from config import CHECK_INTERVAL
    
    bot = CryptoTradingBot()
    
    while True:
        try:
            with app.app_context():
                # Get data
                df = bot.get_klines()
                if df is None:
                    time.sleep(CHECK_INTERVAL)
                    continue
                
                # Add indicators
                df = bot.add_comprehensive_indicators(df)
                
                # Store latest price candle only (avoid duplicates)
                latest_row = df.iloc[-1]
                existing = PriceOHLC.query.filter_by(
                    timestamp=df.index[-1], symbol=TRADING_SYMBOL
                ).first()
                if not existing:
                    price_record = PriceOHLC(
                        timestamp=df.index[-1],
                        symbol=TRADING_SYMBOL,
                        open_price=latest_row['open'],
                        high_price=latest_row['high'],
                        low_price=latest_row['low'],
                        close_price=latest_row['close'],
                        volume=latest_row['volume']
                    )
                    db.session.add(price_record)
                
                # Store indicators
                indicator_record = TechnicalIndicator(
                    timestamp=df.index[-1],
                    symbol=TRADING_SYMBOL,
                    sma=latest_row.get('SMA'),
                    rsi=latest_row.get('RSI'),
                    macd=latest_row.get('MACD'),
                    macd_signal=latest_row.get('MACD_Signal'),
                    macd_diff=latest_row.get('MACD_Diff'),
                    bb_high=latest_row.get('BB_High'),
                    bb_mid=latest_row.get('BB_Mid'),
                    bb_low=latest_row.get('BB_Low')
                )
                
                db.session.add(indicator_record)
                
                # Check signals
                result = bot.check_signal(df)
                
                if result:
                    signal_record = TradeSignal(
                        timestamp=df.index[-1],
                        symbol=TRADING_SYMBOL,
                        signal_type=result['type'],
                        price=latest_row['close'],
                        rsi=latest_row.get('RSI'),
                        sma=latest_row.get('SMA'),
                        description=result['signal'],
                        telegram_sent=True
                    )
                    db.session.add(signal_record)
                    logger.info(f"Signal recorded: {result['type']}")
                
                # Update bot status
                status = BotStatus.query.first()
                if not status:
                    status = BotStatus()
                
                status.last_check = datetime.utcnow()
                status.last_price = latest_row['close']
                status.last_rsi = latest_row.get('RSI')
                status.last_sma = latest_row.get('SMA')
                status.bot_running = True
                
                if result:
                    status.total_signals += 1
                    if result['type'] == 'BUY':
                        status.buy_signals += 1
                    elif result['type'] == 'SELL':
                        status.sell_signals += 1
                
                db.session.add(status)
                db.session.commit()
                
        except Exception as e:
            logger.error(f"❌ Error in bot loop: {e}")
            try:
                with app.app_context():
                    db.session.rollback()
            except Exception:
                pass
        
        time.sleep(CHECK_INTERVAL)


# ==================== Authentication Routes ====================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            user.last_login = datetime.utcnow()
            db.session.commit()
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        flash('Invalid username or password', 'error')
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            first_name='',
            last_name=''
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# ==================== Main Application Routes ====================

@app.route('/')
def index():
    """Home page - redirect to dashboard if logged in, login if not"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('landing.html')

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard with trading data"""
    return render_template('dashboard.html')

@app.route('/portfolio')
@login_required
def portfolio():
    """Portfolio management page"""
    portfolios = Portfolio.query.filter_by(user_id=current_user.id).all()
    return render_template('portfolio.html', portfolios=portfolios)

@app.route('/trading')
@login_required
def trading():
    """Trading interface"""
    return render_template('trading.html')

@app.route('/analytics')
@login_required
def analytics():
    """Advanced analytics page"""
    return render_template('analytics.html')

@app.route('/backtesting')
@login_required
def backtesting():
    """Backtesting interface"""
    return render_template('backtesting.html')

@app.route('/alerts')
@login_required
def alerts():
    """Alerts management"""
    user_alerts = Alert.query.filter_by(user_id=current_user.id).all()
    return render_template('alerts.html', alerts=user_alerts)

@app.route('/settings')
@login_required
def settings():
    """User settings"""
    return render_template('settings.html')

# ==================== API Routes ====================

@app.route('/api/status')
def get_status():
    """Get current bot status"""
    try:
        with app.app_context():
            status = BotStatus.query.first()
            if not status:
                return jsonify({"error": "No status data"}), 404
            return jsonify(status.to_dict())
    except Exception as e:
        logger.error(f"❌ Error getting status: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/signals')
def get_signals():
    """Get recent trade signals"""
    try:
        limit = request.args.get('limit', 50, type=int)
        signals = TradeSignal.query.order_by(TradeSignal.timestamp.desc()).limit(limit).all()
        return jsonify([s.to_dict() for s in signals])
    except Exception as e:
        logger.error(f"❌ Error getting signals: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/latest-signal')
def get_latest_signal():
    """Get the single most recent signal for the notification bell"""
    try:
        signal = TradeSignal.query.order_by(TradeSignal.timestamp.desc()).first()
        if not signal:
            return jsonify({"signal": None})
        return jsonify({"signal": signal.to_dict()})
    except Exception as e:
        return jsonify({"signal": None})

@app.route('/api/predictions/<symbol>')
@login_required
def get_predictions(symbol):
    """Get ML predictions for a symbol"""
    try:
        # Get recent data
        prices = PriceOHLC.query.filter_by(symbol=symbol).order_by(PriceOHLC.timestamp.desc()).limit(100).all()
        if not prices:
            return jsonify({"error": "No data available"}), 404

        # Convert to DataFrame
        df = pd.DataFrame([p.to_dict() for p in prices])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)
        df.sort_index(inplace=True)

        # Add indicators
        if len(df) > 50:
            df['rsi'] = ta.momentum.RSIIndicator(df['close'], window=14).rsi()
            df['sma'] = ta.trend.sma_indicator(df['close'], window=20)

        # Get prediction
        prediction = predictor.predict_price(df, symbol)

        return jsonify({
            'symbol': symbol,
            'prediction': prediction,
            'current_price': df['close'].iloc[-1] if not df.empty else None
        })

    except Exception as e:
        logger.error(f"❌ Error getting predictions: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/portfolio/summary')
@login_required
def get_portfolio_summary():
    """Get portfolio summary for current user"""
    try:
        portfolios = Portfolio.query.filter_by(user_id=current_user.id).all()
        summary = []

        for portfolio in portfolios:
            holdings = Holding.query.filter_by(portfolio_id=portfolio.id).all()
            total_value = portfolio.total_value
            total_cost = sum((h.avg_price * h.quantity) for h in holdings if h.avg_price and h.quantity)

            summary.append({
                'id': portfolio.id,
                'name': portfolio.name,
                'total_value': total_value,
                'total_cost': total_cost,
                'pnl': total_value - total_cost,
                'pnl_percentage': ((total_value - total_cost) / total_cost * 100) if total_cost > 0 else 0,
                'holdings_count': len(holdings)
            })

        return jsonify(summary)

    except Exception as e:
        logger.error(f"❌ Error getting portfolio summary: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/backtest', methods=['POST'])
@login_required
def run_backtest():
    """Run backtest for a strategy"""
    try:
        data = request.get_json()
        strategy_name = data.get('strategy', 'rsi')
        symbol = data.get('symbol', 'BTCUSDT')
        start_date = data.get('start_date')
        end_date = data.get('end_date')

        # Get historical data
        prices = PriceOHLC.query.filter_by(symbol=symbol)
        if start_date:
            prices = prices.filter(PriceOHLC.timestamp >= start_date)
        if end_date:
            prices = prices.filter(PriceOHLC.timestamp <= end_date)

        prices = prices.order_by(PriceOHLC.timestamp).all()

        if not prices:
            return jsonify({"error": "No historical data available"}), 404

        # Convert to DataFrame
        df = pd.DataFrame([p.to_dict() for p in prices])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)

        # Add indicators
        df['rsi'] = ta.momentum.RSIIndicator(df['close'], window=14).rsi()
        df['sma'] = ta.trend.sma_indicator(df['close'], window=20)

        # Select strategy
        if strategy_name == 'rsi':
            strategy_func = Backtester.rsi_strategy
        elif strategy_name == 'sma_crossover':
            strategy_func = Backtester.sma_crossover_strategy
        elif strategy_name == 'macd':
            strategy_func = Backtester.macd_strategy
        else:
            return jsonify({"error": "Unknown strategy"}), 400

        # Run backtest
        result = backtester.run_backtest(strategy_func, df, symbol=symbol)

        # Save result to database
        backtest_result = BacktestResult(
            strategy_name=strategy_name,
            symbol=symbol,
            start_date=df.index[0],
            end_date=df.index[-1],
            initial_balance=backtester.initial_balance,
            final_balance=result['final_balance'],
            total_return=result['total_return'],
            max_drawdown=result['metrics']['max_drawdown'],
            win_rate=result['metrics']['win_rate'],
            total_trades=result['metrics']['total_trades'],
            profitable_trades=result['metrics']['winning_trades'],
            sharpe_ratio=result['metrics']['sharpe_ratio']
        )
        db.session.add(backtest_result)
        db.session.commit()

        return jsonify(result)

    except Exception as e:
        logger.error(f"❌ Error running backtest: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/chart/price')
def get_price_chart():
    """Get price chart data"""
    try:
        hours = request.args.get('hours', 24, type=int)
        since = datetime.utcnow() - timedelta(hours=hours)
        
        prices = PriceOHLC.query.filter(PriceOHLC.timestamp >= since).order_by(PriceOHLC.timestamp).all()
        signals = TradeSignal.query.filter(TradeSignal.timestamp >= since).order_by(TradeSignal.timestamp).all()
        
        if not prices:
            return jsonify({"error": "No data"}), 404
        
        times = [p.timestamp for p in prices]
        closes = [p.close_price for p in prices]
        highs = [p.high_price for p in prices]
        lows = [p.low_price for p in prices]
        
        fig = go.Figure()
        
        # Candlestick data
        fig.add_trace(go.Candlestick(
            x=times,
            open=[p.open_price for p in prices],
            high=highs,
            low=lows,
            close=closes,
            name='BTCUSDT Price'
        ))
        
        # Buy signals
        buy_signals = [s for s in signals if s.signal_type == 'BUY']
        if buy_signals:
            fig.add_trace(go.Scatter(
                x=[s.timestamp for s in buy_signals],
                y=[s.price for s in buy_signals],
                mode='markers',
                name='🟢 Buy Signal',
                marker=dict(size=14, color='#00ff00', symbol='triangle-up', line=dict(color='white', width=2))
            ))
        
        # Sell signals
        sell_signals = [s for s in signals if s.signal_type == 'SELL']
        if sell_signals:
            fig.add_trace(go.Scatter(
                x=[s.timestamp for s in sell_signals],
                y=[s.price for s in sell_signals],
                mode='markers',
                name='🔴 Sell Signal',
                marker=dict(size=14, color='#ff3333', symbol='triangle-down', line=dict(color='white', width=2))
            ))
        
        fig.update_layout(
            title=f'{TRADING_SYMBOL} Price Movement & Signals',
            yaxis_title='Price (USDT)',
            xaxis_title='Time',
            template='plotly_dark',
            hovermode='x unified',
            height=420,
            showlegend=True,
            legend=dict(x=0.01, y=0.99, bgcolor='rgba(0,0,0,0.5)', bordercolor='white', borderwidth=1)
        )
        
        return jsonify(json.loads(fig.to_json()))
    except Exception as e:
        logger.error(f"❌ Error creating price chart: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/chart/indicators')
def get_indicators_chart():
    """Get technical indicators chart"""
    try:
        hours = request.args.get('hours', 24, type=int)
        since = datetime.utcnow() - timedelta(hours=hours)
        
        prices = PriceOHLC.query.filter(PriceOHLC.timestamp >= since).order_by(PriceOHLC.timestamp).all()
        indicators = TechnicalIndicator.query.filter(TechnicalIndicator.timestamp >= since).order_by(TechnicalIndicator.timestamp).all()
        
        if not indicators:
            return jsonify({"error": "No indicator data"}), 404
        
        times = [ind.timestamp for ind in indicators]
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('RSI (14)', 'SMA (20)'),
            vertical_spacing=0.12,
            shared_xaxes=True
        )
        
        # RSI with color fill
        rsi_values = [ind.rsi for ind in indicators]
        
        fig.add_trace(
            go.Scatter(
                x=times,
                y=rsi_values,
                name='RSI (14)',
                line=dict(color='#00d4ff', width=3),
                fill='tozeroy',
                fillcolor='rgba(0, 212, 255, 0.2)'
            ),
            row=1, col=1
        )
        
        # RSI thresholds - simple dashed lines
        fig.add_hline(y=70, line_dash="dash", line_color="#ff3333", line_width=2, annotation_text="Overbought", row=1, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="#00ff00", line_width=2, annotation_text="Oversold", row=1, col=1)
        
        # SMA with Price
        if prices:
            fig.add_trace(
                go.Scatter(
                    x=[p.timestamp for p in prices],
                    y=[p.close_price for p in prices],
                    name='Close Price',
                    line=dict(color='#808080', width=1),
                    opacity=0.6
                ),
                row=2, col=1
            )
        
        fig.add_trace(
            go.Scatter(
                x=times,
                y=[ind.sma for ind in indicators],
                name='SMA (20)',
                line=dict(color='#00d4ff', width=3)
            ),
            row=2, col=1
        )
        
        fig.update_yaxes(title_text="RSI Level", row=1, col=1)
        fig.update_yaxes(title_text="Price (USDT)", row=2, col=1)
        fig.update_layout(
            title='RSI & SMA - Simple View',
            template='plotly_dark',
            hovermode='x unified',
            height=580,
            showlegend=True,
            legend=dict(x=0.01, y=0.99, bgcolor='rgba(0,0,0,0.5)', bordercolor='white', borderwidth=1)
        )
        
        return jsonify(json.loads(fig.to_json()))
    except Exception as e:
        logger.error(f"❌ Error creating indicators chart: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/chart/signals-timeline')
def get_signals_timeline():
    """Get signals timeline chart"""
    try:
        days = request.args.get('days', 7, type=int)
        since = datetime.utcnow() - timedelta(days=days)
        
        signals = TradeSignal.query.filter(TradeSignal.timestamp >= since).order_by(TradeSignal.timestamp).all()
        
        if not signals:
            return jsonify({"error": "No signals"}), 404
        
        # Count signals by type and date
        buy_count = sum(1 for s in signals if s.signal_type == 'BUY')
        sell_count = sum(1 for s in signals if s.signal_type == 'SELL')
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name='Buy Signals',
            y=[buy_count],
            marker_color='green',
            text=buy_count,
            textposition='auto'
        ))
        
        fig.add_trace(go.Bar(
            name='Sell Signals',
            y=[sell_count],
            marker_color='red',
            text=sell_count,
            textposition='auto'
        ))
        
        fig.update_layout(
            title=f'Trading Signals - Last {days} Days',
            yaxis_title='Count',
            template='plotly_dark',
            height=400,
            barmode='group'
        )
        
        return jsonify(json.loads(fig.to_json()))
    except Exception as e:
        logger.error(f"❌ Error creating signals timeline: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/chart/macd')
def get_macd_chart():
    """Get MACD chart"""
    try:
        hours = request.args.get('hours', 24, type=int)
        since = datetime.utcnow() - timedelta(hours=hours)
        
        indicators = TechnicalIndicator.query.filter(TechnicalIndicator.timestamp >= since).order_by(TechnicalIndicator.timestamp).all()
        prices = PriceOHLC.query.filter(PriceOHLC.timestamp >= since).order_by(PriceOHLC.timestamp).all()
        
        if not indicators:
            return jsonify({"error": "No data"}), 404
        
        times = [ind.timestamp for ind in indicators]
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Price', 'MACD'),
            vertical_spacing=0.12,
            shared_xaxes=True
        )
        
        # Price
        if prices:
            fig.add_trace(
                go.Scatter(
                    x=[p.timestamp for p in prices],
                    y=[p.close_price for p in prices],
                    name='Close Price',
                    line=dict(color='blue')
                ),
                row=1, col=1
            )
        
        # MACD
        fig.add_trace(
            go.Scatter(
                x=times,
                y=[ind.macd for ind in indicators],
                name='MACD Line',
                line=dict(color='#00d4ff', width=2)
            ),
            row=2, col=1
        )
        
        # MACD Signal
        fig.add_trace(
            go.Scatter(
                x=times,
                y=[ind.macd_signal for ind in indicators],
                name='Signal Line',
                line=dict(color='#ff6b6b', width=2)
            ),
            row=2, col=1
        )
        
        # MACD Histogram - simple bars
        fig.add_trace(
            go.Bar(
                x=times,
                y=[ind.macd_diff for ind in indicators],
                name='MACD Histogram',
                marker_color=['#00ff00' if x > 0 else '#ff3333' for x in [ind.macd_diff for ind in indicators]],
                opacity=0.5,
                showlegend=True
            ),
            row=2, col=1
        )
        
        fig.update_yaxes(title_text="Price (USDT)", row=1, col=1)
        fig.update_yaxes(title_text="MACD Value", row=2, col=1)
        fig.update_layout(
            title='MACD & Price - Momentum Indicator',
            template='plotly_dark',
            hovermode='x unified',
            height=700
        )
        
        return jsonify(json.loads(fig.to_json()))
    except Exception as e:
        logger.error(f"❌ Error creating MACD chart: {e}")
        return jsonify({"error": str(e)}), 500


# ==================== NEW PROFESSIONAL CHART ENDPOINTS ====================

@app.route('/api/candlestick')
def get_candlestick_data():
    """Get candlestick data for TradingView Lightweight Charts"""
    try:
        timeframe = request.args.get('timeframe', 1440, type=int)  # in minutes
        hours = timeframe / 60
        since = datetime.utcnow() - timedelta(hours=hours)
        
        prices = PriceOHLC.query.filter(PriceOHLC.timestamp >= since).order_by(PriceOHLC.timestamp).all()
        
        if not prices:
            return jsonify({"data": []}), 200
        
        candlestick_data = []
        for p in prices:
            candlestick_data.append({
                "time": int(p.timestamp.timestamp()),
                "open": p.open_price,
                "high": p.high_price,
                "low": p.low_price,
                "close": p.close_price,
                "volume": p.volume
            })
        
        return jsonify({"data": candlestick_data})
    except Exception as e:
        logger.error(f"❌ Error getting candlestick data: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/market-summary')
def get_market_summary():
    """Get market summary statistics"""
    try:
        prices = PriceOHLC.query.order_by(PriceOHLC.timestamp.desc()).limit(288).all()
        
        if not prices:
            return jsonify({"error": "No data"}), 404
        
        prices_reversed = list(reversed(prices))
        closes = [p.close_price for p in prices_reversed]
        volumes = [p.volume for p in prices_reversed]
        
        high_24h = max([p.high_price for p in prices_reversed])
        low_24h = min([p.low_price for p in prices_reversed])
        last_price = prices_reversed[-1].close_price
        first_price = prices_reversed[0].close_price
        change_24h = ((last_price - first_price) / first_price) * 100
        
        # Calculate support and resistance
        recent_highs = sorted(closes)[-5:]
        recent_lows = sorted(closes)[:5]
        resistance = sum(recent_highs) / len(recent_highs)
        support = sum(recent_lows) / len(recent_lows)
        
        return jsonify({
            "last_price": last_price,
            "high_24h": high_24h,
            "low_24h": low_24h,
            "volume_24h": sum(volumes) / 1e8,  # Convert to BTC
            "change_24h": change_24h,
            "support": support,
            "resistance": resistance
        })
    except Exception as e:
        logger.error(f"❌ Error getting market summary: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/technical/rsi')
def get_rsi_technical():
    """Get RSI data for ApexCharts"""
    try:
        hours = request.args.get('hours', 24, type=int)
        since = datetime.utcnow() - timedelta(hours=hours)
        
        indicators = TechnicalIndicator.query.filter(TechnicalIndicator.timestamp >= since).order_by(TechnicalIndicator.timestamp).all()
        
        if not indicators:
            return jsonify({"error": "No data"}), 404
        
        rsi_values = [ind.rsi for ind in indicators]
        timestamps = [int(ind.timestamp.timestamp() * 1000) for ind in indicators]
        
        return jsonify({
            "rsi": rsi_values,
            "timestamps": timestamps
        })
    except Exception as e:
        logger.error(f"❌ Error getting RSI: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/technical/macd')
def get_macd_technical():
    """Get MACD data for ApexCharts"""
    try:
        hours = request.args.get('hours', 24, type=int)
        since = datetime.utcnow() - timedelta(hours=hours)
        
        indicators = TechnicalIndicator.query.filter(TechnicalIndicator.timestamp >= since).order_by(TechnicalIndicator.timestamp).all()
        
        if not indicators:
            return jsonify({"error": "No data"}), 404
        
        macd_values = [ind.macd for ind in indicators]
        signal_values = [ind.macd_signal for ind in indicators]
        timestamps = [int(ind.timestamp.timestamp() * 1000) for ind in indicators]
        
        return jsonify({
            "macd": macd_values,
            "signal": signal_values,
            "timestamps": timestamps
        })
    except Exception as e:
        logger.error(f"❌ Error getting MACD: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/technical/sma')
def get_sma_technical():
    """Get SMA data for ApexCharts"""
    try:
        hours = request.args.get('hours', 24, type=int)
        since = datetime.utcnow() - timedelta(hours=hours)
        
        prices = PriceOHLC.query.filter(PriceOHLC.timestamp >= since).order_by(PriceOHLC.timestamp).all()
        indicators = TechnicalIndicator.query.filter(TechnicalIndicator.timestamp >= since).order_by(TechnicalIndicator.timestamp).all()
        
        if not prices or not indicators:
            return jsonify({"error": "No data"}), 404
        
        price_values = [p.close_price for p in prices]
        sma_values = [ind.sma for ind in indicators]
        timestamps = [int(ind.timestamp.timestamp() * 1000) for ind in indicators]
        
        return jsonify({
            "price": price_values[-len(sma_values):],
            "sma": sma_values,
            "timestamps": timestamps
        })
    except Exception as e:
        logger.error(f"❌ Error getting SMA: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/technical/bollinger')
def get_bollinger_technical():
    """Get Bollinger Bands data for ApexCharts"""
    try:
        hours = request.args.get('hours', 24, type=int)
        since = datetime.utcnow() - timedelta(hours=hours)
        
        prices = PriceOHLC.query.filter(PriceOHLC.timestamp >= since).order_by(PriceOHLC.timestamp).all()
        indicators = TechnicalIndicator.query.filter(TechnicalIndicator.timestamp >= since).order_by(TechnicalIndicator.timestamp).all()
        
        if not prices or not indicators:
            return jsonify({"error": "No data"}), 404
        
        close_values = [p.close_price for p in prices]
        upper_values = [ind.bb_high for ind in indicators]
        middle_values = [ind.bb_mid for ind in indicators]
        lower_values = [ind.bb_low for ind in indicators]
        timestamps = [int(ind.timestamp.timestamp() * 1000) for ind in indicators]
        
        return jsonify({
            "close": close_values[-len(upper_values):],
            "upper": upper_values,
            "middle": middle_values,
            "lower": lower_values,
            "timestamps": timestamps
        })
    except Exception as e:
        logger.error(f"❌ Error getting Bollinger Bands: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/signals')
@login_required
def signals_page():
    """Signals history page"""
    return render_template('signals.html')


@app.route('/analytics_view')
@login_required
def analytics_page():
    """Analytics page (alias kept for backward compat)"""
    return render_template('analytics.html')


@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def server_error(error):
    """500 error handler"""
    logger.error(f"❌ Server error: {error}")
    return jsonify({"error": "Server error"}), 500


if __name__ == '__main__':
    init_db()
    start_bot_thread()
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)
