import pandas as pd
from datetime import datetime
import json

class Portfolio:
    def __init__(self):
        # Separate portfolios for manual vs AI recommendations
        self.manual_positions = {}  # User's manually added coins
        self.ai_positions = {}      # AI-recommended investments
        self.positions = {}         # Legacy support - maps to manual_positions
        
        self.trade_history = []
        self.cash_balance = 10000.0  # Starting with $10,000 mock balance
        
        # Track portfolio types
        self.manual_watchlist = set()  # Coins user manually added to watchlist
        self.ai_recommendations = set()  # AI-recommended coins
    
    def buy(self, symbol, quantity, price, portfolio_type='manual'):
        """Execute a buy order in specified portfolio"""
        total_cost = quantity * price
        
        if total_cost > self.cash_balance:
            raise ValueError("Insufficient cash balance")
        
        # Update cash balance
        self.cash_balance -= total_cost
        
        # Choose portfolio based on type
        target_portfolio = self.manual_positions if portfolio_type == 'manual' else self.ai_positions
        
        # Update position
        if symbol in target_portfolio:
            # Calculate new average price
            current_quantity = target_portfolio[symbol]['quantity']
            current_avg_price = target_portfolio[symbol]['avg_price']
            
            total_quantity = current_quantity + quantity
            total_value = (current_quantity * current_avg_price) + (quantity * price)
            new_avg_price = total_value / total_quantity
            
            target_portfolio[symbol] = {
                'quantity': total_quantity,
                'avg_price': new_avg_price
            }
        else:
            target_portfolio[symbol] = {
                'quantity': quantity,
                'avg_price': price
            }
        
        # Update legacy positions for backward compatibility
        self.positions = self.manual_positions.copy()
        
        # Track coin type
        if portfolio_type == 'manual':
            self.manual_watchlist.add(symbol)
        else:
            self.ai_recommendations.add(symbol)
        
        # Record trade
        self.trade_history.append({
            'timestamp': datetime.now(),
            'symbol': symbol,
            'type': 'BUY',
            'quantity': quantity,
            'price': price,
            'total': total_cost,
            'portfolio_type': portfolio_type
        })
    
    def sell(self, symbol, quantity, price, portfolio_type='manual'):
        """Execute a sell order from specified portfolio"""
        target_portfolio = self.manual_positions if portfolio_type == 'manual' else self.ai_positions
        
        if symbol not in target_portfolio:
            raise ValueError(f"No position found for {symbol} in {portfolio_type} portfolio")
        
        current_quantity = target_portfolio[symbol]['quantity']
        if quantity > current_quantity:
            raise ValueError(f"Insufficient quantity. Available: {current_quantity}")
        
        total_proceeds = quantity * price
        
        # Update cash balance
        self.cash_balance += total_proceeds
        
        # Update position
        remaining_quantity = current_quantity - quantity
        if remaining_quantity == 0:
            del target_portfolio[symbol]
            # Remove from tracking sets if position is closed
            if portfolio_type == 'manual':
                self.manual_watchlist.discard(symbol)
            else:
                self.ai_recommendations.discard(symbol)
        else:
            target_portfolio[symbol]['quantity'] = remaining_quantity
        
        # Update legacy positions
        self.positions = self.manual_positions.copy()
        
        # Record trade
        self.trade_history.append({
            'timestamp': datetime.now(),
            'symbol': symbol,
            'type': 'SELL',
            'quantity': quantity,
            'price': price,
            'total': total_proceeds,
            'portfolio_type': portfolio_type
        })
    
    def get_positions(self, portfolio_type='all'):
        """Get positions from specified portfolio"""
        positions_list = []
        
        if portfolio_type == 'manual':
            source = self.manual_positions
        elif portfolio_type == 'ai':
            source = self.ai_positions
        else:  # 'all' or legacy support
            source = {**self.manual_positions, **self.ai_positions}
        
        for symbol, position in source.items():
            positions_list.append({
                'symbol': symbol,
                'quantity': position['quantity'],
                'avg_price': position['avg_price'],
                'portfolio_type': 'manual' if symbol in self.manual_positions else 'ai'
            })
        return positions_list
    
    def get_manual_positions(self):
        """Get manually added positions"""
        return self.get_positions('manual')
    
    def get_ai_positions(self):
        """Get AI-recommended positions"""
        return self.get_positions('ai')
    
    def add_to_watchlist(self, symbol):
        """Add coin to manual watchlist"""
        self.manual_watchlist.add(symbol.upper())
    
    def remove_from_watchlist(self, symbol):
        """Remove coin from manual watchlist"""
        self.manual_watchlist.discard(symbol.upper())
    
    def get_watchlist(self):
        """Get manual watchlist"""
        return list(self.manual_watchlist)
    
    def get_ai_recommendations(self):
        """Get AI recommendation list"""
        return list(self.ai_recommendations)
    
    def get_position(self, symbol):
        """Get specific position"""
        return self.positions.get(symbol)
    
    def get_total_value(self, current_prices=None):
        """Calculate total portfolio value"""
        total_value = self.cash_balance
        
        if current_prices:
            for symbol, position in self.positions.items():
                if symbol.lower() in current_prices:
                    current_price = current_prices[symbol.lower()]
                    total_value += position['quantity'] * current_price
                else:
                    # Use average price if current price not available
                    total_value += position['quantity'] * position['avg_price']
        else:
            # Use average prices if no current prices provided
            for symbol, position in self.positions.items():
                total_value += position['quantity'] * position['avg_price']
        
        return total_value
    
    def get_total_pnl(self, current_prices=None):
        """Calculate total profit/loss"""
        if not current_prices:
            return 0.0
        
        total_pnl = 0.0
        
        for symbol, position in self.positions.items():
            if symbol.lower() in current_prices:
                current_price = current_prices[symbol.lower()]
                position_pnl = (current_price - position['avg_price']) * position['quantity']
                total_pnl += position_pnl
        
        return total_pnl
    
    def get_position_pnl(self, symbol, current_price):
        """Calculate P&L for a specific position"""
        if symbol not in self.positions:
            return 0.0
        
        position = self.positions[symbol]
        return (current_price - position['avg_price']) * position['quantity']
    
    def get_trade_history(self):
        """Get trade history as DataFrame"""
        if not self.trade_history:
            return pd.DataFrame()
        
        df = pd.DataFrame(self.trade_history)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df.sort_values('timestamp', ascending=False)
    
    def get_portfolio_summary(self, current_prices=None):
        """Get comprehensive portfolio summary"""
        summary = {
            'cash_balance': self.cash_balance,
            'total_positions': len(self.positions),
            'total_trades': len(self.trade_history),
            'total_value': self.get_total_value(current_prices),
            'total_pnl': self.get_total_pnl(current_prices)
        }
        
        return summary
    
    def calculate_portfolio_metrics(self, current_prices=None):
        """Calculate portfolio performance metrics"""
        if not self.trade_history:
            return {}
        
        trades_df = self.get_trade_history()
        
        # Calculate basic metrics
        total_trades = len(trades_df)
        buy_trades = len(trades_df[trades_df['type'] == 'BUY'])
        sell_trades = len(trades_df[trades_df['type'] == 'SELL'])
        
        total_invested = trades_df[trades_df['type'] == 'BUY']['total'].sum()
        total_proceeds = trades_df[trades_df['type'] == 'SELL']['total'].sum()
        
        realized_pnl = total_proceeds - total_invested
        unrealized_pnl = self.get_total_pnl(current_prices) if current_prices else 0
        
        return {
            'total_trades': total_trades,
            'buy_trades': buy_trades,
            'sell_trades': sell_trades,
            'total_invested': total_invested,
            'total_proceeds': total_proceeds,
            'realized_pnl': realized_pnl,
            'unrealized_pnl': unrealized_pnl,
            'total_pnl': realized_pnl + unrealized_pnl
        }
    
    def export_portfolio(self):
        """Export portfolio data to JSON"""
        return {
            'positions': self.positions,
            'trade_history': [
                {
                    **trade,
                    'timestamp': trade['timestamp'].isoformat()
                }
                for trade in self.trade_history
            ],
            'cash_balance': self.cash_balance
        }
    
    def import_portfolio(self, data):
        """Import portfolio data from JSON"""
        self.positions = data.get('positions', {})
        self.cash_balance = data.get('cash_balance', 10000.0)
        
        # Convert timestamp strings back to datetime objects
        trade_history = data.get('trade_history', [])
        self.trade_history = []
        
        for trade in trade_history:
            trade_copy = trade.copy()
            trade_copy['timestamp'] = datetime.fromisoformat(trade['timestamp'])
            self.trade_history.append(trade_copy)
