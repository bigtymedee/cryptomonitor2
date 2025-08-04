import pandas as pd
from datetime import datetime
from utils.auth import AuthManager
import streamlit as st

class UserPortfolio:
    """Portfolio class that saves data to user-specific files"""
    
    def __init__(self, username=None):
        self.username = username
        self.auth_manager = AuthManager()
        self.is_demo = getattr(st.session_state, 'demo_mode', False)
        
        if not self.is_demo and username:
            self.load_from_file()
        else:
            # Demo mode or no user - use session state
            self.init_demo_data()
    
    def init_demo_data(self):
        """Initialize demo portfolio data"""
        if 'demo_portfolio' not in st.session_state:
            st.session_state.demo_portfolio = {
                "cash_balance": 10000.0,
                "manual_positions": {},
                "ai_positions": {},
                "trade_history": [],
                "watchlist": []
            }
        self.data = st.session_state.demo_portfolio
    
    def load_from_file(self):
        """Load portfolio data from user file"""
        if self.username:
            self.data = self.auth_manager.load_user_portfolio(self.username)
        else:
            self.init_demo_data()
    
    def save_to_file(self):
        """Save portfolio data to user file"""
        if not self.is_demo and self.username:
            # Convert pandas DataFrame to dict if needed
            save_data = self.data.copy()
            if 'trade_history' in save_data and isinstance(save_data['trade_history'], pd.DataFrame):
                save_data['trade_history'] = save_data['trade_history'].to_dict('records')
            
            self.auth_manager.save_user_portfolio(self.username, save_data)
        else:
            # Update session state for demo
            st.session_state.demo_portfolio = self.data
    
    def buy(self, symbol: str, quantity: float, price: float, portfolio_type: str = 'manual'):
        """Buy cryptocurrency and save to user data"""
        total_cost = quantity * price
        
        if self.data['cash_balance'] < total_cost:
            raise ValueError("Insufficient funds")
        
        # Deduct cash
        self.data['cash_balance'] -= total_cost
        
        # Add to appropriate portfolio
        positions_key = f"{portfolio_type}_positions"
        
        if symbol in self.data[positions_key]:
            # Update existing position (average cost)
            existing = self.data[positions_key][symbol]
            total_quantity = existing['quantity'] + quantity
            total_cost_basis = (existing['quantity'] * existing['avg_price']) + total_cost
            avg_price = total_cost_basis / total_quantity
            
            self.data[positions_key][symbol] = {
                'symbol': symbol,
                'quantity': total_quantity,
                'avg_price': avg_price
            }
        else:
            # New position
            self.data[positions_key][symbol] = {
                'symbol': symbol,
                'quantity': quantity,
                'avg_price': price
            }
        
        # Add to trade history
        trade = {
            'timestamp': datetime.now(),
            'symbol': symbol,
            'type': 'BUY',
            'quantity': quantity,
            'price': price,
            'total': total_cost,
            'portfolio_type': portfolio_type
        }
        
        if isinstance(self.data.get('trade_history'), list):
            self.data['trade_history'].append(trade)
        else:
            self.data['trade_history'] = [trade]
        
        self.save_to_file()
    
    def sell(self, symbol: str, quantity: float, price: float, portfolio_type: str = 'manual'):
        """Sell cryptocurrency and save to user data"""
        positions_key = f"{portfolio_type}_positions"
        
        if symbol not in self.data[positions_key]:
            raise ValueError(f"No {symbol} position found in {portfolio_type} portfolio")
        
        position = self.data[positions_key][symbol]
        if position['quantity'] < quantity:
            raise ValueError("Insufficient quantity to sell")
        
        # Calculate proceeds
        total_proceeds = quantity * price
        
        # Add cash
        self.data['cash_balance'] += total_proceeds
        
        # Update position
        position['quantity'] -= quantity
        
        # Remove position if quantity is 0
        if position['quantity'] <= 0:
            del self.data[positions_key][symbol]
        
        # Add to trade history
        trade = {
            'timestamp': datetime.now(),
            'symbol': symbol,
            'type': 'SELL',
            'quantity': quantity,
            'price': price,
            'total': total_proceeds,
            'portfolio_type': portfolio_type
        }
        
        if isinstance(self.data.get('trade_history'), list):
            self.data['trade_history'].append(trade)
        else:
            self.data['trade_history'] = [trade]
        
        self.save_to_file()
    
    def get_manual_positions(self):
        """Get manual portfolio positions"""
        positions = []
        for symbol, position in self.data.get('manual_positions', {}).items():
            positions.append(position)
        return positions
    
    def get_ai_positions(self):
        """Get AI portfolio positions"""
        positions = []
        for symbol, position in self.data.get('ai_positions', {}).items():
            positions.append(position)
        return positions
    
    def get_portfolio_summary(self):
        """Get portfolio summary"""
        total_positions = len(self.data.get('manual_positions', {})) + len(self.data.get('ai_positions', {}))
        total_trades = len(self.data.get('trade_history', []))
        
        return {
            'cash_balance': self.data.get('cash_balance', 10000.0),
            'total_positions': total_positions,
            'total_trades': total_trades
        }
    
    def get_trade_history(self):
        """Get trade history as DataFrame"""
        trades = self.data.get('trade_history', [])
        if not trades:
            return pd.DataFrame()
        
        # Convert to DataFrame if it's a list
        if isinstance(trades, list):
            df = pd.DataFrame(trades)
            if not df.empty and 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            return df.sort_values('timestamp', ascending=False) if not df.empty else df
        
        return trades
    
    def add_to_watchlist(self, symbol: str):
        """Add coin to watchlist"""
        if 'watchlist' not in self.data:
            self.data['watchlist'] = []
        
        if symbol not in self.data['watchlist']:
            self.data['watchlist'].append(symbol)
            self.save_to_file()
    
    def remove_from_watchlist(self, symbol: str):
        """Remove coin from watchlist"""
        if 'watchlist' in self.data and symbol in self.data['watchlist']:
            self.data['watchlist'].remove(symbol)
            self.save_to_file()
    
    def get_watchlist(self):
        """Get watchlist"""
        return self.data.get('watchlist', [])
    
    def add_to_ai_portfolio(self, symbol: str, quantity: float, price: float):
        """Add investment to AI portfolio (used by auto-investor)"""
        self.buy(symbol, quantity, price, 'ai')