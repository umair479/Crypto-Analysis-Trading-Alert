"""
Advanced Trading Bot with ML predictions and comprehensive indicators
"""
import sys
import time
import logging
from datetime import datetime
import pandas as pd
import requests
from binance.spot import Spot
import ta
from config import *

# Conditional ML import
try:
    from ml_predictor import CryptoPredictor
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    print("Warning: ML predictor not available. ML features will be disabled.")

try:
    from portfolio_manager import PortfolioManager
    PORTFOLIO_AVAILABLE = True
except ImportError:
    PORTFOLIO_AVAILABLE = False
    print("Warning: Portfolio manager not available. Portfolio features will be disabled.")

# make sure stdout/stderr use UTF-8 so emojis and other unicode characters
# don't cause logging errors on Windows consoles (which default to cp1252).
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CryptoTradingBot:
    def __init__(self):
        """Initialize the advanced trading bot"""
        try:
            self.client = Spot(
                api_key=BINANCE_API_KEY,
                api_secret=BINANCE_API_SECRET,
                base_url=BINANCE_BASE_URL
            )

            # Initialize ML predictor (conditional)
            if ML_AVAILABLE:
                self.predictor = CryptoPredictor()
                logger.info("✅ ML predictions enabled")
            else:
                self.predictor = None
                logger.warning("⚠️ ML predictions disabled - TensorFlow not available")

            # Initialize portfolio manager (conditional)
            if PORTFOLIO_AVAILABLE:
                self.portfolio = PortfolioManager(initial_balance=10000.0)
                logger.info("✅ Portfolio management active")
            else:
                self.portfolio = None
                logger.warning("⚠️ Portfolio management disabled - portfolio_manager not available")

            # Multi-exchange support
            self.exchanges = {
                'binance': self.client
            }

            logger.info("🤖 Advanced Crypto Trading Bot initialized")
            logger.info("✅ Multi-indicator analysis ready")

        except Exception as e:
            logger.error(f"❌ Failed to initialize bot: {e}")
            raise

    def send_telegram(self, message):
        """Telegram disabled — alerts shown on website only"""
        return False

    def get_klines(self, symbol=TRADING_SYMBOL, interval=TRADING_INTERVAL,
                   limit=KLINES_LIMIT, exchange='binance'):
        """Get candlestick data from exchange"""
        try:
            if exchange == 'binance':
                raw_klines = self.client.klines(symbol=symbol, interval=interval, limit=limit)
            else:
                logger.error(f"Exchange {exchange} not supported")
                return None

            df = pd.DataFrame(raw_klines, columns=[
                "time", "open", "high", "low", "close", "volume",
                "close_time", "quote_asset_volume", "num_trades",
                "taker_buy_base", "taker_buy_quote", "ignore"
            ])

            # Data cleaning
            df["time"] = pd.to_datetime(df["time"], unit='ms')
            df.set_index("time", inplace=True)

            # Convert to float
            numeric_columns = ["open", "high", "low", "close", "volume"]
            df[numeric_columns] = df[numeric_columns].astype(float)

            return df[["open", "high", "low", "close", "volume"]]
        except Exception as e:
            logger.error(f"❌ Error fetching klines from {exchange}: {e}")
            return None

    def add_comprehensive_indicators(self, df):
        """Add comprehensive technical indicators"""
        try:
            if df is None or len(df) < 50:  # Need more data for advanced indicators
                logger.warning("⚠️ Insufficient data for comprehensive indicators")
                return df

            # Basic indicators
            df["SMA"] = ta.trend.sma_indicator(df["close"], window=SMA_WINDOW)
            df["EMA"] = ta.trend.ema_indicator(df["close"], window=EMA_WINDOW)
            df["RSI"] = ta.momentum.RSIIndicator(df["close"], window=RSI_WINDOW).rsi()

            # Bollinger Bands
            bb = ta.volatility.BollingerBands(df["close"], window=BB_WINDOW, window_dev=BB_STD_DEV)
            df["BB_High"] = bb.bollinger_hband()
            df["BB_Mid"] = bb.bollinger_mavg()
            df["BB_Low"] = bb.bollinger_lband()

            # MACD
            macd = ta.trend.MACD(df["close"], window_fast=MACD_FAST, window_slow=MACD_SLOW, window_sign=MACD_SIGNAL)
            df["MACD"] = macd.macd()
            df["MACD_Signal"] = macd.macd_signal()
            df["MACD_Diff"] = macd.macd_diff()

            # Stochastic Oscillator
            stoch = ta.momentum.StochasticOscillator(df["high"], df["low"], df["close"],
                                                    window=STOCH_K, smooth_window=STOCH_SMOOTH)
            df["Stoch_K"] = stoch.stoch()
            df["Stoch_D"] = stoch.stoch_signal()

            # Williams %R
            df["Williams_R"] = ta.momentum.WilliamsRIndicator(df["high"], df["low"], df["close"],
                                                            lbp=WILLIAMS_R_PERIOD).williams_r()

            # Commodity Channel Index
            df["CCI"] = ta.trend.CCIIndicator(df["high"], df["low"], df["close"],
                                            window=CCI_PERIOD).cci()

            # Average True Range
            df["ATR"] = ta.volatility.AverageTrueRange(df["high"], df["low"], df["close"],
                                                      window=ATR_PERIOD).average_true_range()

            # ADX (Average Directional Index)
            adx = ta.trend.ADXIndicator(df["high"], df["low"], df["close"], window=ADX_PERIOD)
            df["ADX"] = adx.adx()

            # Additional momentum indicators
            df["ROC"] = ta.momentum.ROCIndicator(df["close"]).roc()  # Rate of Change
            df["MFI"] = ta.volume.MFIIndicator(df["high"], df["low"], df["close"], df["volume"]).money_flow_index()

            logger.info("✅ Comprehensive indicators calculated")
            return df

        except Exception as e:
            logger.error(f"❌ Error adding comprehensive indicators: {e}")
            return df

    def get_ml_prediction(self, df, symbol=TRADING_SYMBOL):
        """Get ML prediction for the symbol"""
        try:
            if not self.predictor:
                return None
            prediction = self.predictor.predict_price(df, symbol)
            direction = self.predictor.predict_direction(df, symbol)
            technical_score = self.predictor.calculate_technical_score(df)

            return {
                'price_prediction': prediction,
                'direction_prediction': direction,
                'technical_score': technical_score
            }

        except Exception as e:
            logger.error(f"❌ Error getting ML prediction: {e}")
            return None

    def advanced_signal_analysis(self, df):
        """Advanced multi-factor signal analysis"""
        try:
            if df is None or len(df) < 10:
                return None

            signals = []
            confidence = 0.0

            # RSI signals
            rsi = df["RSI"].iloc[-1]
            if not pd.isna(rsi):
                if rsi < RSI_BUY_THRESHOLD:
                    signals.append("RSI Oversold")
                    confidence += 0.3
                elif rsi > RSI_SELL_THRESHOLD:
                    signals.append("RSI Overbought")
                    confidence -= 0.3

            # Moving average signals
            close = df["close"].iloc[-1]
            sma = df["SMA"].iloc[-1] if "SMA" in df.columns else close
            ema = df["EMA"].iloc[-1] if "EMA" in df.columns else close

            if not pd.isna(sma) and not pd.isna(ema):
                if close > sma and close > ema:
                    signals.append("Above MAs")
                    confidence += 0.2
                elif close < sma and close < ema:
                    signals.append("Below MAs")
                    confidence -= 0.2

            # MACD signals
            if "MACD" in df.columns and "MACD_Signal" in df.columns:
                macd = df["MACD"].iloc[-1]
                signal = df["MACD_Signal"].iloc[-1]
                if not pd.isna(macd) and not pd.isna(signal):
                    if macd > signal:
                        signals.append("MACD Bullish")
                        confidence += 0.2
                    elif macd < signal:
                        signals.append("MACD Bearish")
                        confidence -= 0.2

            # Bollinger Bands signals
            if "BB_High" in df.columns and "BB_Low" in df.columns:
                bb_high = df["BB_High"].iloc[-1]
                bb_low = df["BB_Low"].iloc[-1]
                if not pd.isna(bb_high) and not pd.isna(bb_low):
                    if close < bb_low:
                        signals.append("Near Lower BB")
                        confidence += 0.2
                    elif close > bb_high:
                        signals.append("Near Upper BB")
                        confidence -= 0.2

            # Stochastic signals
            if "Stoch_K" in df.columns and "Stoch_D" in df.columns:
                stoch_k = df["Stoch_K"].iloc[-1]
                stoch_d = df["Stoch_D"].iloc[-1]
                if not pd.isna(stoch_k) and not pd.isna(stoch_d):
                    if stoch_k < 20 and stoch_d < 20:
                        signals.append("Stoch Oversold")
                        confidence += 0.1
                    elif stoch_k > 80 and stoch_d > 80:
                        signals.append("Stoch Overbought")
                        confidence -= 0.1

            # Determine signal type
            signal_type = "HOLD"
            if confidence > 0.3:
                signal_type = "BUY"
            elif confidence < -0.3:
                signal_type = "SELL"

            return {
                'type': signal_type,
                'confidence': abs(confidence),
                'signals': signals,
                'analysis': f"Multi-factor analysis: {', '.join(signals)}"
            }

        except Exception as e:
            logger.error(f"❌ Error in advanced signal analysis: {e}")
            return None

    def check_signal(self, df):
        """Enhanced signal checking with ML and multi-factor analysis"""
        try:
            if df is None or len(df) < 1:
                return None

            last_price = df["close"].iloc[-1]
            timestamp = datetime.utcnow()

            # Get advanced signal analysis
            advanced_signal = self.advanced_signal_analysis(df)

            # Get ML predictions
            ml_prediction = self.get_ml_prediction(df)

            # Combine signals
            signal_type = "HOLD"
            confidence = 0.5
            reasons = []

            if advanced_signal:
                signal_type = advanced_signal['type']
                confidence = advanced_signal['confidence']
                reasons.extend(advanced_signal['signals'])

            # Incorporate ML prediction
            if ml_prediction and ml_prediction['direction_prediction']:
                ml_direction = ml_prediction['direction_prediction']
                if ml_direction['direction'] == 'UP' and signal_type == 'HOLD':
                    signal_type = 'BUY'
                    confidence = ml_direction['confidence']
                    reasons.append(f"ML predicts {ml_direction['change_percent']:.1f}% increase")
                elif ml_direction['direction'] == 'DOWN' and signal_type == 'HOLD':
                    signal_type = 'SELL'
                    confidence = ml_direction['confidence']
                    reasons.append(f"ML predicts {abs(ml_direction['change_percent']):.1f}% decrease")

            if signal_type == "HOLD":
                return None

            # Create detailed signal message
            signal_message = f"""🚨 {signal_type} SIGNAL 🚨

💰 Price: ${last_price:.2f}
🎯 Confidence: {confidence:.1%}
📊 Signals: {', '.join(reasons)}

📈 Technical Analysis:
• RSI: {df["RSI"].iloc[-1]:.1f}
• SMA: ${df["SMA"].iloc[-1]:.2f}
• MACD: {df["MACD"].iloc[-1]:.4f}

⏰ {timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}"""

            logger.info(f"🔔 {signal_type} signal generated with {confidence:.1%} confidence")

            return {
                "signal": signal_message,
                "type": signal_type,
                "confidence": confidence,
                "price": last_price,
                "reasons": reasons,
                "indicators": {
                    "rsi": df["RSI"].iloc[-1],
                    "sma": df["SMA"].iloc[-1],
                    "macd": df["MACD"].iloc[-1] if "MACD" in df.columns else None
                }
            }

        except Exception as e:
            logger.error(f"❌ Error in enhanced signal check: {e}")
            return None

    def run(self):
        """Main bot loop with enhanced features"""
        logger.info(f"🤖 Starting Advanced Bot for {TRADING_SYMBOL} ({TRADING_INTERVAL})")
        logger.info(f"⏱️ Check interval: {CHECK_INTERVAL} seconds")
        logger.info(f"🧠 ML predictions: Enabled")
        logger.info(f"📊 Multi-indicator analysis: Enabled")

        while True:
            try:
                # Get data and add comprehensive indicators
                df = self.get_klines()
                if df is None:
                    logger.warning("⚠️ Failed to get klines, retrying...")
                    time.sleep(CHECK_INTERVAL)
                    continue

                df = self.add_comprehensive_indicators(df)

                # Check for signals
                result = self.check_signal(df)

                if result:
                    logger.info(f"🚨 {result['type']} signal at ${result['price']:.2f}")
                    self.send_telegram(result['signal'])
                else:
                    logger.info("⏸️ No signal at the moment")

            except Exception as e:
                logger.error(f"❌ Unexpected error in main loop: {e}")

            # Wait before next check
            time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    bot = CryptoTradingBot()
    bot.run()
