"""
Backtesting module for trading strategies
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Optional, Tuple
import matplotlib.pyplot as plt
import seaborn as sns

logger = logging.getLogger(__name__)

class Backtester:
    """Advanced backtesting engine for trading strategies"""

    def __init__(self, initial_balance: float = 10000.0, commission: float = 0.001):
        self.initial_balance = initial_balance
        self.commission = commission
        self.results = {}

    def run_backtest(self, strategy_func, df: pd.DataFrame,
                    start_date: str = None, end_date: str = None,
                    symbol: str = "BTCUSDT") -> Dict:
        """Run backtest for a given strategy"""

        try:
            # Filter data by date range
            if start_date:
                df = df[df.index >= pd.to_datetime(start_date)]
            if end_date:
                df = df[df.index <= pd.to_datetime(end_date)]

            if df.empty:
                return {"error": "No data available for the specified date range"}

            # Initialize portfolio
            balance = self.initial_balance
            position = 0  # 0 = no position, 1 = long
            entry_price = 0
            trades = []
            portfolio_values = []

            # Run strategy
            for i in range(len(df)):
                current_data = df.iloc[:i+1]
                current_row = df.iloc[i]

                # Get signal from strategy
                signal = strategy_func(current_data)

                # Execute trades
                if signal == 'BUY' and position == 0:
                    # Buy signal
                    position = 1
                    entry_price = current_row['close']
                    trade_cost = entry_price * (1 + self.commission)
                    balance -= trade_cost

                    trades.append({
                        'timestamp': current_row.name,
                        'type': 'BUY',
                        'price': entry_price,
                        'balance_after': balance
                    })

                elif signal == 'SELL' and position == 1:
                    # Sell signal
                    position = 0
                    exit_price = current_row['close']
                    trade_value = exit_price * (1 - self.commission)
                    balance += trade_value

                    pnl = (exit_price - entry_price) / entry_price

                    trades.append({
                        'timestamp': current_row.name,
                        'type': 'SELL',
                        'price': exit_price,
                        'pnl': pnl,
                        'balance_after': balance
                    })

                # Record portfolio value
                current_value = balance
                if position == 1:
                    current_value += current_row['close']

                portfolio_values.append({
                    'timestamp': current_row.name,
                    'value': current_value,
                    'position': position
                })

            # Calculate metrics
            metrics = self._calculate_metrics(trades, portfolio_values, df)

            result = {
                'symbol': symbol,
                'start_date': df.index[0],
                'end_date': df.index[-1],
                'initial_balance': self.initial_balance,
                'final_balance': balance,
                'total_return': (balance - self.initial_balance) / self.initial_balance,
                'trades': trades,
                'portfolio_values': portfolio_values,
                'metrics': metrics
            }

            self.results[symbol] = result
            return result

        except Exception as e:
            logger.error(f"Error running backtest: {e}")
            return {"error": str(e)}

    def _calculate_metrics(self, trades: List[Dict], portfolio_values: List[Dict], df: pd.DataFrame) -> Dict:
        """Calculate comprehensive backtesting metrics"""

        if not trades:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'profit_factor': 0,
                'max_drawdown': 0,
                'sharpe_ratio': 0,
                'volatility': 0
            }

        # Basic trade metrics
        winning_trades = [t for t in trades if t.get('pnl', 0) > 0]
        losing_trades = [t for t in trades if t.get('pnl', 0) < 0]

        total_trades = len(trades) // 2  # Each complete trade = buy + sell
        win_rate = len(winning_trades) / total_trades if total_trades > 0 else 0

        # P&L metrics
        pnl_values = [t['pnl'] for t in trades if 'pnl' in t]
        avg_win = np.mean([t['pnl'] for t in winning_trades]) if winning_trades else 0
        avg_loss = abs(np.mean([t['pnl'] for t in losing_trades])) if losing_trades else 0

        profit_factor = (sum([t['pnl'] for t in winning_trades]) /
                        abs(sum([t['pnl'] for t in losing_trades]))) if losing_trades else float('inf')

        # Portfolio metrics
        values = [pv['value'] for pv in portfolio_values]
        returns = pd.Series(values).pct_change().dropna()

        # Maximum drawdown
        cumulative = (1 + returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min()

        # Sharpe ratio (annualized, assuming daily returns)
        if len(returns) > 1:
            sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252)
        else:
            sharpe_ratio = 0

        # Volatility
        volatility = returns.std() * np.sqrt(252)

        return {
            'total_trades': total_trades,
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'volatility': volatility,
            'best_trade': max(pnl_values) if pnl_values else 0,
            'worst_trade': min(pnl_values) if pnl_values else 0,
            'avg_trade': np.mean(pnl_values) if pnl_values else 0
        }

    def compare_strategies(self, results: Dict[str, Dict]) -> pd.DataFrame:
        """Compare multiple strategy results"""
        comparison_data = []

        for strategy_name, result in results.items():
            if 'metrics' in result:
                metrics = result['metrics']
                comparison_data.append({
                    'Strategy': strategy_name,
                    'Total Return': result.get('total_return', 0),
                    'Win Rate': metrics.get('win_rate', 0),
                    'Profit Factor': metrics.get('profit_factor', 0),
                    'Max Drawdown': metrics.get('max_drawdown', 0),
                    'Sharpe Ratio': metrics.get('sharpe_ratio', 0),
                    'Total Trades': metrics.get('total_trades', 0)
                })

        return pd.DataFrame(comparison_data)

    def generate_report(self, result: Dict, output_path: str = None) -> str:
        """Generate detailed backtest report"""

        if 'error' in result:
            return f"Backtest Error: {result['error']}"

        report = f"""
BACKTESTING REPORT
==================

Strategy: {result.get('symbol', 'Unknown')}
Period: {result['start_date']} to {result['end_date']}

PERFORMANCE SUMMARY
------------------
Initial Balance: ${result['initial_balance']:,.2f}
Final Balance: ${result['final_balance']:,.2f}
Total Return: {result['total_return']:.2%}
Commission Rate: {self.commission:.2%}

TRADE STATISTICS
----------------
Total Trades: {result['metrics']['total_trades']}
Winning Trades: {result['metrics']['winning_trades']}
Losing Trades: {result['metrics']['losing_trades']}
Win Rate: {result['metrics']['win_rate']:.1%}

PROFITABILITY METRICS
--------------------
Average Win: {result['metrics']['avg_win']:.2%}
Average Loss: {result['metrics']['avg_loss']:.2%}
Profit Factor: {result['metrics']['profit_factor']:.2f}
Best Trade: {result['metrics']['best_trade']:.2%}
Worst Trade: {result['metrics']['worst_trade']:.2%}

RISK METRICS
------------
Maximum Drawdown: {result['metrics']['max_drawdown']:.2%}
Sharpe Ratio: {result['metrics']['sharpe_ratio']:.2f}
Volatility: {result['metrics']['volatility']:.2%}
"""

        if output_path:
            with open(output_path, 'w') as f:
                f.write(report)

        return report

    def plot_results(self, result: Dict, save_path: str = None):
        """Generate performance plots"""

        if 'error' in result or not result.get('portfolio_values'):
            return

        # Set style
        plt.style.use('default')
        sns.set_palette("husl")

        # Create subplots
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))

        # Portfolio value over time
        values = result['portfolio_values']
        timestamps = [v['timestamp'] for v in values]
        portfolio_vals = [v['value'] for v in values]

        ax1.plot(timestamps, portfolio_vals, linewidth=2, label='Portfolio Value')
        ax1.axhline(y=self.initial_balance, color='r', linestyle='--', alpha=0.7, label='Initial Balance')
        ax1.set_title('Portfolio Value Over Time')
        ax1.set_ylabel('Value ($)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        # Drawdown chart
        returns = pd.Series(portfolio_vals).pct_change().fillna(0)
        cumulative = (1 + returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max

        ax2.fill_between(timestamps, 0, drawdown, color='red', alpha=0.3)
        ax2.set_title('Drawdown')
        ax2.set_ylabel('Drawdown (%)')
        ax2.grid(True, alpha=0.3)

        # Trade P&L distribution
        trades = [t for t in result['trades'] if 'pnl' in t]
        if trades:
            pnl_values = [t['pnl'] for t in trades]
            ax3.hist(pnl_values, bins=20, alpha=0.7, edgecolor='black')
            ax3.axvline(x=0, color='r', linestyle='--', alpha=0.7)
            ax3.set_title('Trade P&L Distribution')
            ax3.set_xlabel('P&L (%)')
            ax3.set_ylabel('Frequency')
            ax3.grid(True, alpha=0.3)

        # Monthly returns heatmap (if enough data)
        if len(values) > 30:
            df_values = pd.DataFrame(values)
            df_values['timestamp'] = pd.to_datetime(df_values['timestamp'])
            df_values.set_index('timestamp', inplace=True)

            monthly_returns = df_values['value'].resample('M').last().pct_change().fillna(0)

            # Create monthly returns matrix
            monthly_matrix = monthly_returns.groupby([monthly_returns.index.year, monthly_returns.index.month]).first().unstack()

            sns.heatmap(monthly_matrix, annot=True, fmt='.1%', cmap='RdYlGn', center=0, ax=ax4)
            ax4.set_title('Monthly Returns')
        else:
            ax4.text(0.5, 0.5, 'Insufficient data for\nmonthly returns heatmap',
                    ha='center', va='center', transform=ax4.transAxes)
            ax4.set_title('Monthly Returns')

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            plt.show()

        plt.close()

    # Pre-built strategies
    @staticmethod
    def rsi_strategy(data, rsi_overbought=70, rsi_oversold=30):
        """RSI-based strategy"""
        if len(data) < 14 or 'rsi' not in data.columns:
            return 'HOLD'

        current_rsi = data['rsi'].iloc[-1]

        if current_rsi <= rsi_oversold:
            return 'BUY'
        elif current_rsi >= rsi_overbought:
            return 'SELL'
        else:
            return 'HOLD'

    @staticmethod
    def sma_crossover_strategy(data, short_period=9, long_period=21):
        """SMA crossover strategy"""
        if len(data) < long_period:
            return 'HOLD'

        short_sma = data['close'].rolling(short_period).mean()
        long_sma = data['close'].rolling(long_period).mean()

        if short_sma.iloc[-1] > long_sma.iloc[-1] and short_sma.iloc[-2] <= long_sma.iloc[-2]:
            return 'BUY'
        elif short_sma.iloc[-1] < long_sma.iloc[-1] and short_sma.iloc[-2] >= long_sma.iloc[-2]:
            return 'SELL'
        else:
            return 'HOLD'

    @staticmethod
    def macd_strategy(data):
        """MACD strategy"""
        if len(data) < 26 or 'macd' not in data.columns or 'macd_signal' not in data.columns:
            return 'HOLD'

        macd = data['macd'].iloc[-1]
        signal = data['macd_signal'].iloc[-1]
        prev_macd = data['macd'].iloc[-2]
        prev_signal = data['macd_signal'].iloc[-2]

        if macd > signal and prev_macd <= prev_signal:
            return 'BUY'
        elif macd < signal and prev_macd >= prev_signal:
            return 'SELL'
        else:
            return 'HOLD'

    @staticmethod
    def bollinger_bands_strategy(data, bb_threshold=0.1):
        """Bollinger Bands mean reversion strategy"""
        if len(data) < 20 or 'bb_high' not in data.columns or 'bb_low' not in data.columns:
            return 'HOLD'

        close = data['close'].iloc[-1]
        bb_high = data['bb_high'].iloc[-1]
        bb_low = data['bb_low'].iloc[-1]

        # Buy when price touches lower band, sell when touches upper band
        if close <= bb_low * (1 + bb_threshold):
            return 'BUY'
        elif close >= bb_high * (1 - bb_threshold):
            return 'SELL'
        else:
            return 'HOLD'