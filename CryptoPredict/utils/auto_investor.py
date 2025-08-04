from datetime import datetime, timedelta
import pandas as pd
from typing import Dict, List, Tuple
import random


class AutoInvestor:
    def __init__(self, portfolio, investment_analyzer, crypto_api):
        self.portfolio = portfolio
        self.investment_analyzer = investment_analyzer
        self.crypto_api = crypto_api
        self.last_investment_check = None
        self.investment_cooldown_hours = 24  # Check for new investments once per day
        
        # Investment parameters
        self.max_positions = 15  # Maximum total positions
        self.investment_per_coin = 1000  # Base investment amount per coin
        self.established_coin_amount = 1000  # Amount per established coin
        self.shitcoin_amount = 500  # Amount per shitcoin (smaller)
        self.shitcoin_allocation = 0.3  # 30% of portfolio for shitcoins
        self.established_allocation = 0.7  # 70% for established coins
        
        # Risk management
        self.max_position_size = 2000  # Maximum investment per position
        self.min_score_threshold = 6.0  # Minimum score for auto-investment
        self.shitcoin_min_score = 5.5  # Lower threshold for shitcoins
        
    def should_check_investments(self) -> bool:
        """Check if it's time to look for new investments"""
        if self.last_investment_check is None:
            return True
        
        time_since_last_check = datetime.now() - self.last_investment_check
        return time_since_last_check.total_seconds() >= (self.investment_cooldown_hours * 3600)
    
    def auto_invest(self) -> Dict:
        """Automatically invest in promising opportunities"""
        if not self.should_check_investments():
            return {
                'status': 'skipped',
                'message': f'Too soon since last check. Wait {self.investment_cooldown_hours} hours between auto-investments.',
                'investments': []
            }
        
        try:
            # Get current portfolio status
            portfolio_summary = self.portfolio.get_portfolio_summary()
            current_positions = len(self.portfolio.get_positions())
            available_cash = portfolio_summary['cash_balance']
            
            if current_positions >= self.max_positions:
                return {
                    'status': 'max_positions',
                    'message': f'Already at maximum {self.max_positions} positions.',
                    'investments': []
                }
            
            if available_cash < 500:  # Need at least $500 to invest
                return {
                    'status': 'insufficient_funds',
                    'message': f'Insufficient cash: ${available_cash:.2f}. Need at least $500.',
                    'investments': []
                }
            
            # Get investment opportunities
            opportunities = self.investment_analyzer.get_investment_opportunities()
            
            # Find new investment candidates
            investments_made = []
            
            # Invest in established coins (70% allocation)
            established_investments = self._find_established_investments(
                opportunities['top_performers'], 
                available_cash * self.established_allocation
            )
            investments_made.extend(established_investments)
            
            # Invest in shitcoins (30% allocation) 
            shitcoin_investments = self._find_shitcoin_investments(
                opportunities['shitcoins'],
                available_cash * self.shitcoin_allocation
            )
            investments_made.extend(shitcoin_investments)
            
            # Execute the investments
            executed_investments = []
            for investment in investments_made:
                try:
                    success = self._execute_investment(investment)
                    if success:
                        executed_investments.append(investment)
                except Exception as e:
                    print(f"Failed to execute investment in {investment['symbol']}: {e}")
            
            # Update last check time
            self.last_investment_check = datetime.now()
            
            return {
                'status': 'completed',
                'message': f'Auto-investment completed. Made {len(executed_investments)} new investments.',
                'investments': executed_investments,
                'total_invested': sum([inv['amount'] for inv in executed_investments])
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Auto-investment failed: {str(e)}',
                'investments': []
            }
    
    def _find_established_investments(self, top_performers: pd.DataFrame, allocation: float) -> List[Dict]:
        """Find established coins to invest in"""
        investments = []
        
        if top_performers.empty:
            return investments
        
        # Filter for strong candidates
        candidates = top_performers[
            (top_performers['investment_score'] >= self.min_score_threshold) &
            (top_performers['recommendation'].isin(['STRONG BUY', 'BUY']))
        ].copy()
        
        # Remove coins we already own in AI portfolio
        current_positions = self.portfolio.get_ai_positions()
        owned_symbols = [pos['symbol'].lower() for pos in current_positions]
        candidates = candidates[~candidates['symbol'].isin(owned_symbols)]
        
        if candidates.empty:
            return investments
        
        # Sort by investment score and take top candidates
        candidates = candidates.sort_values('investment_score', ascending=False)
        
        remaining_allocation = allocation
        max_investments = min(5, len(candidates))  # Max 5 established positions
        
        for i, (_, coin) in enumerate(candidates.head(max_investments).iterrows()):
            if remaining_allocation < 500:  # Need at least $500 per investment
                break
                
            # Calculate investment amount based on score and remaining allocation
            base_investment = min(self.established_coin_amount, remaining_allocation / (max_investments - i))
            score_multiplier = coin['investment_score'] / 10  # 0.6-1.0 multiplier
            investment_amount = min(base_investment * score_multiplier, self.max_position_size)
            
            if investment_amount >= 500:
                # Get platform information
                platforms = self.crypto_api.get_coin_platforms(coin['symbol'])
                platform_names = [p['name'] for p in platforms[:3]]  # Top 3 platforms
                
                investments.append({
                    'symbol': coin['symbol'],
                    'name': coin['name'],
                    'amount': investment_amount,
                    'current_price': coin['current_price'],
                    'quantity': investment_amount / coin['current_price'],
                    'type': 'established',
                    'score': coin['investment_score'],
                    'recommendation': coin['recommendation'],
                    'reasoning': f"Auto-selected: Score {coin['investment_score']:.1f}/10, {coin['recommendation']}",
                    'platforms': platforms,
                    'top_platforms': platform_names
                })
                remaining_allocation -= investment_amount
        
        return investments
    
    def _find_shitcoin_investments(self, shitcoins: pd.DataFrame, allocation: float) -> List[Dict]:
        """Find shitcoins to invest in"""
        investments = []
        
        if shitcoins.empty:
            return investments
        
        # Filter for promising shitcoins
        candidates = shitcoins[
            (shitcoins['shitcoin_score'] >= self.shitcoin_min_score) &
            (shitcoins['recommendation'].isin(['HIGH POTENTIAL', 'MODERATE POTENTIAL'])) &
            (shitcoins['total_volume'] >= 50000)  # Ensure some liquidity
        ].copy()
        
        # Remove coins we already own in AI portfolio
        current_positions = self.portfolio.get_ai_positions()
        owned_symbols = [pos['symbol'].lower() for pos in current_positions]
        candidates = candidates[~candidates['symbol'].isin(owned_symbols)]
        
        if candidates.empty:
            return investments
        
        # Sort by shitcoin score and take top candidates
        candidates = candidates.sort_values('shitcoin_score', ascending=False)
        
        remaining_allocation = allocation
        max_investments = min(3, len(candidates))  # Max 3 shitcoin positions (higher risk)
        
        for i, (_, coin) in enumerate(candidates.head(max_investments).iterrows()):
            if remaining_allocation < 200:  # Smaller minimum for shitcoins
                break
            
            # Use dedicated shitcoin investment amount
            base_investment = min(self.shitcoin_amount, remaining_allocation / (max_investments - i))
            score_multiplier = coin['shitcoin_score'] / 10
            investment_amount = min(base_investment * score_multiplier, self.shitcoin_amount * 2)  # Max 2x shitcoin amount
            
            if investment_amount >= 200:
                # Get platform information for shitcoins
                platforms = self.crypto_api.get_coin_platforms(coin['symbol'])
                platform_names = [p['name'] for p in platforms[:3]]  # Top 3 platforms
                
                investments.append({
                    'symbol': coin['symbol'],
                    'name': coin['name'],
                    'amount': investment_amount,
                    'current_price': coin['current_price'],
                    'quantity': investment_amount / coin['current_price'],
                    'type': 'shitcoin',
                    'score': coin['shitcoin_score'],
                    'recommendation': coin['recommendation'],
                    'risk_level': coin['risk_level'],
                    'reasoning': f"Auto-selected shitcoin: Score {coin['shitcoin_score']:.1f}/10, {coin['recommendation']}, {coin['risk_level']} risk",
                    'platforms': platforms,
                    'top_platforms': platform_names
                })
                remaining_allocation -= investment_amount
        
        return investments
    
    def _execute_investment(self, investment: Dict) -> bool:
        """Execute a single investment"""
        try:
            # Get current price to ensure accuracy
            current_price = self.crypto_api.get_current_price(investment['symbol'])
            if not current_price:
                current_price = investment['current_price']  # Fallback to cached price
            
            # Calculate quantity based on current price
            quantity = investment['amount'] / current_price
            
            # Execute the buy order in AI portfolio
            self.portfolio.buy(
                symbol=investment['symbol'].upper(),
                quantity=quantity,
                price=current_price,
                portfolio_type='ai'
            )
            
            # Update investment record with actual execution data
            investment['executed_price'] = current_price
            investment['executed_quantity'] = quantity
            investment['execution_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            return True
            
        except Exception as e:
            print(f"Investment execution failed for {investment['symbol']}: {e}")
            return False
    
    def get_auto_investment_status(self) -> Dict:
        """Get status of auto-investment system"""
        portfolio_summary = self.portfolio.get_portfolio_summary()
        
        next_check_time = None
        if self.last_investment_check:
            next_check = self.last_investment_check + timedelta(hours=self.investment_cooldown_hours)
            next_check_time = next_check.strftime('%Y-%m-%d %H:%M:%S')
        
        return {
            'auto_investment_enabled': True,
            'last_check': self.last_investment_check.strftime('%Y-%m-%d %H:%M:%S') if self.last_investment_check else 'Never',
            'next_check': next_check_time or 'Ready now',
            'current_positions': portfolio_summary['total_positions'],
            'max_positions': self.max_positions,
            'available_cash': portfolio_summary['cash_balance'],
            'cooldown_hours': self.investment_cooldown_hours,
            'allocation': {
                'established_coins': f"{self.established_allocation*100:.0f}%",
                'shitcoins': f"{self.shitcoin_allocation*100:.0f}%"
            }
        }
    
    def configure_auto_investment(self, **kwargs):
        """Configure auto-investment parameters"""
        if 'max_positions' in kwargs:
            self.max_positions = kwargs['max_positions']
        if 'investment_per_coin' in kwargs:
            self.investment_per_coin = kwargs['investment_per_coin']
            # Also update established coin amount if not separately specified
            if 'established_coin_amount' not in kwargs:
                self.established_coin_amount = kwargs['investment_per_coin']
        if 'established_coin_amount' in kwargs:
            self.established_coin_amount = kwargs['established_coin_amount']
        if 'shitcoin_amount' in kwargs:
            self.shitcoin_amount = kwargs['shitcoin_amount']
        if 'max_position_size' in kwargs:
            self.max_position_size = kwargs['max_position_size']
        if 'cooldown_hours' in kwargs:
            self.investment_cooldown_hours = kwargs['cooldown_hours']
        if 'shitcoin_allocation' in kwargs:
            self.shitcoin_allocation = kwargs['shitcoin_allocation']
            self.established_allocation = 1.0 - self.shitcoin_allocation
        if 'min_score_threshold' in kwargs:
            self.min_score_threshold = kwargs['min_score_threshold']
        if 'shitcoin_min_score' in kwargs:
            self.shitcoin_min_score = kwargs['shitcoin_min_score']
    
    def force_investment_check(self):
        """Force an immediate investment check (bypass cooldown)"""
        self.last_investment_check = None
        return self.auto_invest()