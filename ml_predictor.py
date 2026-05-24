"""
Machine Learning module for crypto price predictions
"""
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_squared_error, r2_score
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout
import joblib
import os
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class CryptoPredictor:
    """Advanced ML predictor for cryptocurrency prices"""

    def __init__(self, model_path="models/"):
        self.model_path = model_path
        self.scaler = MinMaxScaler()
        self.models = {}
        self.ensure_model_directory()

    def ensure_model_directory(self):
        """Create model directory if it doesn't exist"""
        if not os.path.exists(self.model_path):
            os.makedirs(self.model_path)

    def prepare_features(self, df):
        """Prepare features for ML models"""
        features = []

        # Technical indicators
        if 'rsi' in df.columns:
            features.append(df['rsi'].fillna(50))
        if 'sma' in df.columns:
            features.append(df['sma'].fillna(df['close']))
        if 'ema' in df.columns:
            features.append(df['ema'].fillna(df['close']))
        if 'macd' in df.columns:
            features.append(df['macd'].fillna(0))
        if 'bb_high' in df.columns and 'bb_low' in df.columns:
            features.append((df['close'] - df['bb_low']) / (df['bb_high'] - df['bb_low']).fillna(1))

        # Price-based features
        features.append(df['close'])
        features.append(df['close'].pct_change().fillna(0))  # Price change
        features.append(df['volume'].fillna(0))

        # Volatility features
        features.append(df['high'] - df['low'])  # Daily range
        features.append((df['close'] - df['open']) / df['open'].fillna(1))  # Daily return

        return pd.DataFrame(features).T.fillna(0)

    def train_random_forest(self, df, symbol="BTCUSDT", test_size=0.2):
        """Train Random Forest model for price prediction"""
        try:
            # Prepare features
            X = self.prepare_features(df)
            y = df['close'].shift(-1).fillna(df['close'])  # Predict next price

            # Remove last row (no target)
            X = X[:-1]
            y = y[:-1]

            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=42
            )

            # Train model
            model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )
            model.fit(X_train, y_train)

            # Evaluate
            y_pred = model.predict(X_test)
            mse = mean_squared_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)

            # Save model
            model_path = os.path.join(self.model_path, f"rf_{symbol.lower()}.joblib")
            joblib.dump(model, model_path)

            logger.info(f"Random Forest model trained for {symbol}. MSE: {mse:.4f}, R²: {r2:.4f}")

            return {
                'model': model,
                'mse': mse,
                'r2': r2,
                'feature_importance': dict(zip(X.columns, model.feature_importances_))
            }

        except Exception as e:
            logger.error(f"Error training Random Forest: {e}")
            return None

    def train_lstm(self, df, symbol="BTCUSDT", sequence_length=60):
        """Train LSTM model for time series prediction"""
        try:
            # Prepare data
            data = df['close'].values.reshape(-1, 1)
            scaled_data = self.scaler.fit_transform(data)

            X, y = [], []
            for i in range(sequence_length, len(scaled_data)):
                X.append(scaled_data[i-sequence_length:i, 0])
                y.append(scaled_data[i, 0])

            X, y = np.array(X), np.array(y)
            X = np.reshape(X, (X.shape[0], X.shape[1], 1))

            # Split data
            split = int(0.8 * len(X))
            X_train, X_test = X[:split], X[split:]
            y_train, y_test = y[:split], y[split:]

            # Build LSTM model
            model = Sequential([
                LSTM(units=50, return_sequences=True, input_shape=(X_train.shape[1], 1)),
                Dropout(0.2),
                LSTM(units=50, return_sequences=False),
                Dropout(0.2),
                Dense(units=25),
                Dense(units=1)
            ])

            model.compile(optimizer='adam', loss='mean_squared_error')
            model.fit(X_train, y_train, epochs=50, batch_size=32, verbose=0)

            # Evaluate
            y_pred = model.predict(X_test)
            mse = mean_squared_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)

            # Save model
            model_path = os.path.join(self.model_path, f"lstm_{symbol.lower()}.h5")
            model.save(model_path)

            logger.info(f"LSTM model trained for {symbol}. MSE: {mse:.4f}, R²: {r2:.4f}")

            return {
                'model': model,
                'mse': mse,
                'r2': r2,
                'scaler': self.scaler
            }

        except Exception as e:
            logger.error(f"Error training LSTM: {e}")
            return None

    def predict_price(self, df, symbol="BTCUSDT", model_type="rf"):
        """Make price predictions using trained models"""
        try:
            # Load model
            if model_type == "rf":
                model_path = os.path.join(self.model_path, f"rf_{symbol.lower()}.joblib")
                if not os.path.exists(model_path):
                    return None
                model = joblib.load(model_path)
            elif model_type == "lstm":
                model_path = os.path.join(self.model_path, f"lstm_{symbol.lower()}.h5")
                if not os.path.exists(model_path):
                    return None
                model = load_model(model_path)
                scaler_path = os.path.join(self.model_path, f"scaler_{symbol.lower()}.joblib")
                scaler = joblib.load(scaler_path) if os.path.exists(scaler_path) else self.scaler
            else:
                return None

            # Prepare latest features
            latest_data = self.prepare_features(df).tail(1)

            if model_type == "rf":
                prediction = model.predict(latest_data)[0]
                confidence = 0.7  # Placeholder confidence
            else:
                # LSTM prediction
                sequence = df['close'].tail(60).values.reshape(-1, 1)
                scaled_sequence = scaler.transform(sequence)
                scaled_sequence = np.reshape(scaled_sequence, (1, scaled_sequence.shape[0], 1))
                scaled_prediction = model.predict(scaled_sequence)[0][0]
                prediction = scaler.inverse_transform([[scaled_prediction]])[0][0]
                confidence = 0.8  # Placeholder confidence

            return {
                'prediction': prediction,
                'confidence': confidence,
                'model_type': model_type,
                'timestamp': datetime.utcnow()
            }

        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            return None

    def predict_direction(self, df, symbol="BTCUSDT"):
        """Predict price direction (up/down)"""
        try:
            current_price = df['close'].iloc[-1]
            prediction = self.predict_price(df, symbol)

            if prediction:
                predicted_price = prediction['prediction']
                direction = "UP" if predicted_price > current_price else "DOWN"
                confidence = prediction['confidence']

                return {
                    'direction': direction,
                    'current_price': current_price,
                    'predicted_price': predicted_price,
                    'confidence': confidence,
                    'change_percent': ((predicted_price - current_price) / current_price) * 100
                }

            return None

        except Exception as e:
            logger.error(f"Error predicting direction: {e}")
            return None

    def calculate_technical_score(self, df):
        """Calculate technical analysis score for buy/sell signals"""
        try:
            latest = df.iloc[-1]

            score = 0
            signals = []

            # RSI signals
            if 'rsi' in df.columns:
                rsi = latest.get('rsi', 50)
                if rsi < 30:
                    score += 2
                    signals.append("RSI Oversold")
                elif rsi > 70:
                    score -= 2
                    signals.append("RSI Overbought")
                elif rsi < 40:
                    score += 1
                    signals.append("RSI Bullish")
                elif rsi > 60:
                    score -= 1
                    signals.append("RSI Bearish")

            # Moving average signals
            if 'sma' in df.columns and 'close' in df.columns:
                close = latest['close']
                sma = latest.get('sma', close)
                if close > sma:
                    score += 1
                    signals.append("Price above SMA")
                else:
                    score -= 1
                    signals.append("Price below SMA")

            # MACD signals
            if 'macd' in df.columns and 'macd_signal' in df.columns:
                macd = latest.get('macd', 0)
                signal = latest.get('macd_signal', 0)
                if macd > signal:
                    score += 1
                    signals.append("MACD Bullish")
                else:
                    score -= 1
                    signals.append("MACD Bearish")

            # Bollinger Bands
            if 'bb_high' in df.columns and 'bb_low' in df.columns:
                close = latest['close']
                bb_high = latest.get('bb_high', close * 1.1)
                bb_low = latest.get('bb_low', close * 0.9)

                if close < bb_low:
                    score += 2
                    signals.append("Price near lower BB")
                elif close > bb_high:
                    score -= 2
                    signals.append("Price near upper BB")

            return {
                'score': score,
                'signals': signals,
                'recommendation': 'BUY' if score > 1 else 'SELL' if score < -1 else 'HOLD'
            }

        except Exception as e:
            logger.error(f"Error calculating technical score: {e}")
            return {'score': 0, 'signals': [], 'recommendation': 'HOLD'}