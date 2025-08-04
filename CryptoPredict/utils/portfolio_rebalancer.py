import streamlit as st
import pandas as pd
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import json

class PortfolioRebalancer:
    """Portfolio rebalancing assistant with multiple strategies"""
    
    def __init__(self, portfolio, crypto_api):
        self.portfolio = portfolio
        self.crypto_api = crypto_api
        
    def get_current_portfolio_allocation(self) -> Dict:
        """Get current portfolio allocation with values"""
        manual_positions = self.portfolio.get_manual_positions()
        ai_positions = self.portfolio.get_ai_positions()
        
        # Calculate current values
        current_allocation = {}
        total_value = 0
        
        # Process manual positions
        for position in manual_positions:
            symbol = position['symbol'].lower()
            current_price = self.crypto_api.get_current_price(symbol)
            if current_price:
                value = position['quantity'] * current_price
                current_allocation[position['symbol']] = {
                    'quantity': position['quantity'],
                    'value': value,
                    'price': current_price,
                    'portfolio_type': 'manual'
                }
                total_value += value
        
        # Process AI positions
        for position in ai_positions:
            symbol = position['symbol'].lower()
            current_price = self.crypto_api.get_current_price(symbol)
            if current_price:
                value = position['quantity'] * current_price
                if position['symbol'] in current_allocation:
                    # Combine with manual position
                    current_allocation[position['symbol']]['quantity'] += position['quantity']
                    current_allocation[position['symbol']]['value'] += value
                else:
                    current_allocation[position['symbol']] = {
                        'quantity': position['quantity'],
                        'value': value,
                        'price': current_price,
                        'portfolio_type': 'ai'
                    }
                total_value += value
        
        # Calculate percentages
        for symbol in current_allocation:
            current_allocation[symbol]['percentage'] = (
                current_allocation[symbol]['value'] / total_value * 100 if total_value > 0 else 0
            )
        
        return {
            'allocations': current_allocation,
            'total_value': total_value,
            'cash_balance': self.portfolio.get_portfolio_summary()['cash_balance']
        }
    
    def create_balanced_strategy(self) -> Dict:
        """Create a balanced investment strategy"""
        return {
            'name': 'Balanced Portfolio',
            'description': 'Diversified allocation across major cryptocurrencies',
            'allocations': {
                'BTC': 40.0,  # Bitcoin - Store of value
                'ETH': 30.0,  # Ethereum - Smart contracts
                'ADA': 10.0,  # Cardano - Research-driven
                'SOL': 8.0,   # Solana - High performance
                'DOT': 7.0,   # Polkadot - Interoperability  
                'LINK': 5.0   # Chainlink - Oracle network
            }
        }
    
    def create_conservative_strategy(self) -> Dict:
        """Create a conservative investment strategy"""
        return {
            'name': 'Conservative Portfolio',
            'description': 'Focus on established cryptocurrencies with lower volatility',
            'allocations': {
                'BTC': 60.0,  # Bitcoin dominance
                'ETH': 25.0,  # Ethereum
                'ADA': 8.0,   # Cardano
                'LTC': 4.0,   # Litecoin
                'XRP': 3.0    # Ripple
            }
        }
    
    def create_aggressive_strategy(self) -> Dict:
        """Create an aggressive growth strategy"""
        return {
            'name': 'Aggressive Growth',
            'description': 'Higher allocation to growth-oriented cryptocurrencies',
            'allocations': {
                'ETH': 35.0,  # Ethereum - DeFi growth
                'SOL': 20.0,  # Solana - High performance
                'BTC': 20.0,  # Bitcoin - Base allocation
                'ADA': 10.0,  # Cardano - Smart contracts
                'DOT': 8.0,   # Polkadot - Interoperability
                'LINK': 4.0,  # Chainlink - Oracle
                'BNB': 3.0    # Binance Coin - Exchange token
            }
        }
    
    def create_defi_focused_strategy(self) -> Dict:
        """Create a DeFi-focused strategy"""
        return {
            'name': 'DeFi Focus',
            'description': 'Concentrated on decentralized finance protocols',
            'allocations': {
                'ETH': 45.0,  # Ethereum - DeFi base
                'BTC': 25.0,  # Bitcoin - Stability
                'ADA': 12.0,  # Cardano - Smart contracts
                'SOL': 10.0,  # Solana - DeFi ecosystem
                'DOT': 5.0,   # Polkadot - Cross-chain DeFi
                'LINK': 3.0   # Chainlink - DeFi oracles
            }
        }
    
    def get_rebalancing_strategies(self) -> List[Dict]:
        """Get all available rebalancing strategies"""
        return [
            self.create_balanced_strategy(),
            self.create_conservative_strategy(),
            self.create_aggressive_strategy(),
            self.create_defi_focused_strategy()
        ]
    
    def calculate_rebalancing_trades(self, target_strategy: Dict, total_investment: float = None) -> Dict:
        """Calculate trades needed to rebalance to target strategy"""
        current_portfolio = self.get_current_portfolio_allocation()
        
        if total_investment is None:
            total_investment = current_portfolio['total_value'] + current_portfolio['cash_balance']
        
        target_allocations = target_strategy['allocations']
        current_allocations = current_portfolio['allocations']
        
        trades = []
        
        # Calculate target values for each asset
        for symbol, target_percentage in target_allocations.items():
            target_value = total_investment * (target_percentage / 100)
            current_value = current_allocations.get(symbol, {}).get('value', 0)
            
            difference = target_value - current_value
            
            if abs(difference) > 10:  # Only trade if difference > $10
                current_price = self.crypto_api.get_current_price(symbol.lower())
                if current_price:
                    if difference > 0:
                        # Need to buy more
                        quantity_to_buy = difference / current_price
                        trades.append({
                            'action': 'BUY',
                            'symbol': symbol,
                            'quantity': quantity_to_buy,
                            'value': difference,
                            'price': current_price,
                            'reason': f'Increase {symbol} allocation to {target_percentage}%'
                        })
                    else:
                        # Need to sell some
                        quantity_to_sell = abs(difference) / current_price
                        current_quantity = current_allocations.get(symbol, {}).get('quantity', 0)
                        
                        if quantity_to_sell <= current_quantity:
                            trades.append({
                                'action': 'SELL',
                                'symbol': symbol,
                                'quantity': quantity_to_sell,
                                'value': abs(difference),
                                'price': current_price,
                                'reason': f'Reduce {symbol} allocation to {target_percentage}%'
                            })
        
        # Calculate cash needed/generated
        cash_needed = sum(trade['value'] for trade in trades if trade['action'] == 'BUY')
        cash_generated = sum(trade['value'] for trade in trades if trade['action'] == 'SELL')
        net_cash_needed = cash_needed - cash_generated
        
        return {
            'trades': trades,
            'cash_needed': cash_needed,
            'cash_generated': cash_generated,
            'net_cash_needed': net_cash_needed,
            'feasible': net_cash_needed <= current_portfolio['cash_balance'],
            'target_strategy': target_strategy,
            'total_investment': total_investment
        }
    
    def execute_rebalancing(self, rebalancing_plan: Dict) -> Dict:
        """Execute the rebalancing trades"""
        if not rebalancing_plan['feasible']:
            return {
                'success': False,
                'error': f"Insufficient cash. Need ${rebalancing_plan['net_cash_needed']:.2f} more."
            }
        
        executed_trades = []
        failed_trades = []
        
        # Execute sell orders first to generate cash
        sell_trades = [trade for trade in rebalancing_plan['trades'] if trade['action'] == 'SELL']
        buy_trades = [trade for trade in rebalancing_plan['trades'] if trade['action'] == 'BUY']
        
        # Execute sells
        for trade in sell_trades:
            try:
                # Try to sell from manual portfolio first, then AI
                try:
                    self.portfolio.sell(
                        trade['symbol'],
                        trade['quantity'],
                        trade['price'],
                        'manual'
                    )
                except:
                    self.portfolio.sell(
                        trade['symbol'],
                        trade['quantity'],
                        trade['price'],
                        'ai'
                    )
                
                executed_trades.append(trade)
                
            except Exception as e:
                failed_trades.append({**trade, 'error': str(e)})
        
        # Execute buys
        for trade in buy_trades:
            try:
                self.portfolio.buy(
                    trade['symbol'],
                    trade['quantity'],
                    trade['price'],
                    'manual'  # Default to manual portfolio for rebalancing
                )
                executed_trades.append(trade)
                
            except Exception as e:
                failed_trades.append({**trade, 'error': str(e)})
        
        return {
            'success': len(failed_trades) == 0,
            'executed_trades': executed_trades,
            'failed_trades': failed_trades,
            'total_trades': len(executed_trades),
            'rebalancing_strategy': rebalancing_plan['target_strategy']['name']
        }
    
    def analyze_portfolio_drift(self) -> Dict:
        """Analyze how much the portfolio has drifted from targets"""
        # This would compare against a saved target allocation
        # For now, return drift analysis against balanced strategy
        balanced_strategy = self.create_balanced_strategy()
        current_portfolio = self.get_current_portfolio_allocation()
        
        drift_analysis = {}
        total_drift = 0
        
        for symbol, target_percentage in balanced_strategy['allocations'].items():
            current_percentage = current_portfolio['allocations'].get(symbol, {}).get('percentage', 0)
            drift = abs(current_percentage - target_percentage)
            drift_analysis[symbol] = {
                'target': target_percentage,
                'current': current_percentage,
                'drift': drift
            }
            total_drift += drift
        
        return {
            'drift_analysis': drift_analysis,
            'total_drift': total_drift,
            'needs_rebalancing': total_drift > 15,  # Threshold: 15% total drift
            'recommendation': 'Consider rebalancing' if total_drift > 15 else 'Portfolio is well balanced'
        }
    
    def create_custom_strategy(self, allocations: Dict[str, float]) -> Dict:
        """Create a custom rebalancing strategy"""
        total_allocation = sum(allocations.values())
        
        if abs(total_allocation - 100.0) > 0.1:
            raise ValueError(f"Allocations must sum to 100%, got {total_allocation}%")
        
        return {
            'name': 'Custom Strategy',
            'description': 'User-defined allocation strategy',
            'allocations': allocations
        }
    
    def save_rebalancing_history(self, rebalancing_result: Dict):
        """Save rebalancing history for user"""
        if hasattr(self.portfolio, 'username') and self.portfolio.username:
            try:
                from utils.auth import AuthManager
                auth_manager = AuthManager()
                user_dir = auth_manager.get_user_data_path(self.portfolio.username)
                
                history_file = f"{user_dir}/rebalancing_history.json"
                
                # Load existing history
                try:
                    with open(history_file, 'r') as f:
                        history = json.load(f)
                except FileNotFoundError:
                    history = []
                
                # Add new rebalancing record
                record = {
                    'timestamp': datetime.now().isoformat(),
                    'strategy': rebalancing_result.get('rebalancing_strategy', 'Unknown'),
                    'trades_executed': rebalancing_result.get('total_trades', 0),
                    'success': rebalancing_result.get('success', False),
                    'executed_trades': rebalancing_result.get('executed_trades', []),
                    'failed_trades': rebalancing_result.get('failed_trades', [])
                }
                
                history.append(record)
                
                # Keep only last 50 records
                history = history[-50:]
                
                # Save history
                with open(history_file, 'w') as f:
                    json.dump(history, f, indent=2, default=str)
                    
            except Exception as e:
                st.error(f"Error saving rebalancing history: {str(e)}")
    
    def get_rebalancing_history(self) -> List[Dict]:
        """Get user's rebalancing history"""
        if not hasattr(self.portfolio, 'username') or not self.portfolio.username:
            return []
        
        try:
            from utils.auth import AuthManager
            auth_manager = AuthManager()
            user_dir = auth_manager.get_user_data_path(self.portfolio.username)
            
            history_file = f"{user_dir}/rebalancing_history.json"
            
            with open(history_file, 'r') as f:
                history = json.load(f)
            
            return history[-10:]  # Return last 10 rebalancing events
            
        except FileNotFoundError:
            return []
        except Exception as e:
            st.error(f"Error loading rebalancing history: {str(e)}")
            return []