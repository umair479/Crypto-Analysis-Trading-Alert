"""
Portfolio management module for tracking investments and performance
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_DOWN
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

class PortfolioManager:
    """Advanced portfolio management system"""

    def __init__(self, initial_balance: float = 10000.0):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.positions = {}  # symbol -> position data
        self.transactions = []
        self.portfolio_history = []

    def add_position(self, symbol: str, quantity: float, price: float, timestamp: datetime = None):
        """Add or update a position"""
        if timestamp is None:
            timestamp = datetime.utcnow()

        if symbol not in self.positions:
            self.positions[symbol] = {
                'quantity': 0,
                'avg_price': 0,
                'total_cost': 0,
                'current_price': price,
                'last_updated': timestamp
            }

        position = self.positions[symbol]
        total_quantity = position['quantity'] + quantity
        total_cost = position['total_cost'] + (quantity * price)

        if total_quantity > 0:
            position['avg_price'] = total_cost / total_quantity
            position['quantity'] = total_quantity
            position['total_cost'] = total_cost
        else:
            # Closing position
            position['quantity'] = 0
            position['avg_price'] = 0
            position['total_cost'] = 0

        position['current_price'] = price
        position['last_updated'] = timestamp

        # Record transaction
        self.transactions.append({
            'timestamp': timestamp,
            'symbol': symbol,
            'type': 'BUY' if quantity > 0 else 'SELL',
            'quantity': abs(quantity),
            'price': price,
            'total': abs(quantity * price)
        })

    def update_prices(self, price_data: Dict[str, float], timestamp: datetime = None):
        """Update current prices for all positions"""
        if timestamp is None:
            timestamp = datetime.utcnow()

        for symbol, price in price_data.items():
            if symbol in self.positions:
                self.positions[symbol]['current_price'] = price
                self.positions[symbol]['last_updated'] = timestamp

        # Record portfolio snapshot
        self._record_portfolio_snapshot(timestamp)

    def _record_portfolio_snapshot(self, timestamp: datetime):
        """Record current portfolio state"""
        total_value = self.current_balance
        holdings_value = 0

        for symbol, position in self.positions.items():
            if position['quantity'] > 0:
                holdings_value += position['quantity'] * position['current_price']

        total_value += holdings_value

        self.portfolio_history.append({
            'timestamp': timestamp,
            'total_value': total_value,
            'cash_balance': self.current_balance,
            'holdings_value': holdings_value,
            'total_pnl': total_value - self.initial_balance,
            'pnl_percentage': ((total_value - self.initial_balance) / self.initial_balance) * 100
        })

    def get_position_summary(self, symbol: str = None) -> Dict:
        """Get position summary for a symbol or all positions"""
        if symbol:
            if symbol not in self.positions:
                return {}
            position = self.positions[symbol]
            current_value = position['quantity'] * position['current_price']
            pnl = current_value - position['total_cost']
            pnl_percentage = (pnl / position['total_cost']) * 100 if position['total_cost'] > 0 else 0

            return {
                'symbol': symbol,
                'quantity': position['quantity'],
                'avg_price': position['avg_price'],
                'current_price': position['current_price'],
                'current_value': current_value,
                'total_cost': position['total_cost'],
                'pnl': pnl,
                'pnl_percentage': pnl_percentage,
                'last_updated': position['last_updated']
            }

        # All positions summary
        total_value = self.current_balance
        total_cost = 0
        total_pnl = 0

        positions_summary = []
        for sym, pos in self.positions.items():
            if pos['quantity'] > 0:
                summary = self.get_position_summary(sym)
                positions_summary.append(summary)
                total_value += summary['current_value']
                total_cost += summary['total_cost']
                total_pnl += summary['pnl']

        return {
            'positions': positions_summary,
            'total_portfolio_value': total_value,
            'total_cash': self.current_balance,
            'total_positions_value': total_value - self.current_balance,
            'total_cost_basis': total_cost,
            'total_pnl': total_pnl,
            'total_pnl_percentage': ((total_value - self.initial_balance) / self.initial_balance) * 100,
            'position_count': len([p for p in positions_summary if p['quantity'] > 0])
        }

    def calculate_risk_metrics(self) -> Dict:
        """Calculate portfolio risk metrics"""
        if not self.portfolio_history:
            return {}

        # Get returns
        values = [h['total_value'] for h in self.portfolio_history]
        returns = pd.Series(values).pct_change().dropna()

        if len(returns) < 2:
            return {}

        # Sharpe Ratio (assuming 0% risk-free rate)
        sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252)  # Annualized

        # Maximum Drawdown
        cumulative = (1 + returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min()

        # Volatility (annualized)
        volatility = returns.std() * np.sqrt(252)

        # Win Rate
        winning_days = len([r for r in returns if r > 0])
        win_rate = winning_days / len(returns)

        return {
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'volatility': volatility,
            'win_rate': win_rate,
            'total_return': (values[-1] - values[0]) / values[0],
            'best_day': returns.max(),
            'worst_day': returns.min()
        }

    def get_performance_chart_data(self, days: int = 30) -> List[Dict]:
        """Get performance data for charting"""
        if not self.portfolio_history:
            return []

        # Filter last N days
        cutoff = datetime.utcnow() - timedelta(days=days)
        recent_history = [h for h in self.portfolio_history if h['timestamp'] >= cutoff]

        return [{
            'timestamp': h['timestamp'].isoformat(),
            'total_value': h['total_value'],
            'pnl_percentage': h['pnl_percentage'],
            'holdings_value': h['holdings_value'],
            'cash_balance': h['cash_balance']
        } for h in recent_history]

    def execute_trade(self, symbol: str, side: str, quantity: float,
                     price: float, fee: float = 0.001) -> bool:
        """Execute a trade with fee calculation"""
        try:
            total_cost = quantity * price
            fee_amount = total_cost * fee

            if side.upper() == 'BUY':
                if self.current_balance < total_cost + fee_amount:
                    logger.warning(f"Insufficient balance for {symbol} buy")
                    return False
                self.current_balance -= (total_cost + fee_amount)
                self.add_position(symbol, quantity, price)
            elif side.upper() == 'SELL':
                if symbol not in self.positions or self.positions[symbol]['quantity'] < quantity:
                    logger.warning(f"Insufficient {symbol} position for sell")
                    return False
                self.current_balance += (total_cost - fee_amount)
                self.add_position(symbol, -quantity, price)
            else:
                logger.error(f"Invalid trade side: {side}")
                return False

            logger.info(f"Executed {side} {quantity} {symbol} at {price}")
            return True

        except Exception as e:
            logger.error(f"Error executing trade: {e}")
            return False

    def rebalance_portfolio(self, target_allocations: Dict[str, float],
                          current_prices: Dict[str, float]) -> List[Dict]:
        """Rebalance portfolio to target allocations"""
        trades = []

        try:
            total_value = self.get_position_summary()['total_portfolio_value']

            for symbol, target_pct in target_allocations.items():
                target_value = total_value * target_pct
                current_quantity = self.positions.get(symbol, {}).get('quantity', 0)
                current_price = current_prices.get(symbol, current_quantity * self.positions.get(symbol, {}).get('current_price', 0) / current_quantity if current_quantity > 0 else 0)

                if current_price == 0:
                    continue

                current_value = current_quantity * current_price
                value_difference = target_value - current_value

                if abs(value_difference) > 10:  # Minimum trade threshold
                    trade_quantity = value_difference / current_price
                    side = 'BUY' if trade_quantity > 0 else 'SELL'

                    trades.append({
                        'symbol': symbol,
                        'side': side,
                        'quantity': abs(trade_quantity),
                        'price': current_price,
                        'reason': 'rebalance'
                    })

            return trades

        except Exception as e:
            logger.error(f"Error rebalancing portfolio: {e}")
            return []

    def get_allocation_data(self) -> List[Dict]:
        """Get current portfolio allocation data for pie chart"""
        summary = self.get_position_summary()

        allocations = [{
            'asset': 'Cash',
            'value': summary['total_cash'],
            'percentage': (summary['total_cash'] / summary['total_portfolio_value']) * 100
        }]

        for position in summary['positions']:
            if position['quantity'] > 0:
                allocations.append({
                    'asset': position['symbol'],
                    'value': position['current_value'],
                    'percentage': (position['current_value'] / summary['total_portfolio_value']) * 100
                })

        return allocations

    def export_portfolio_data(self) -> Dict:
        """Export complete portfolio data for backup/analysis"""
        return {
            'initial_balance': self.initial_balance,
            'current_balance': self.current_balance,
            'positions': self.positions,
            'transactions': self.transactions,
            'portfolio_history': self.portfolio_history,
            'export_timestamp': datetime.utcnow().isoformat()
        }