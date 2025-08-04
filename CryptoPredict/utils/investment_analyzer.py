import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import requests

class InvestmentAnalyzer:
    def __init__(self, crypto_api):
        self.crypto_api = crypto_api
        
    def analyze_top_performers(self, timeframe_days: int = 30, min_market_cap: float = 1e9) -> pd.DataFrame:
        """Analyze top performing coins with strong fundamentals for best returns"""
        try:
            # Get top coins by market cap
            url = "https://api.coingecko.com/api/v3/coins/markets"
            params = {
                'vs_currency': 'usd',
                'order': 'market_cap_desc',
                'per_page': 100,
                'page': 1,
                'sparkline': False,
                'price_change_percentage': f'{timeframe_days}d'
            }
            
            response = requests.get(url, params=params)
            if response.status_code == 429:
                return pd.DataFrame()
                
            data = response.json()
            df = pd.DataFrame(data)
            
            if df.empty:
                return df
            
            # Filter by minimum market cap
            df = df[df['market_cap'] >= min_market_cap].copy()
            
            # Calculate investment scores
            df['momentum_score'] = self._calculate_momentum_score(df)
            df['fundamentals_score'] = self._calculate_fundamentals_score(df)
            df['risk_score'] = self._calculate_risk_score(df)
            df['investment_score'] = (df['momentum_score'] * 0.4 + 
                                    df['fundamentals_score'] * 0.4 + 
                                    df['risk_score'] * 0.2)
            
            # Add investment recommendation
            df['recommendation'] = df['investment_score'].apply(self._get_investment_recommendation)
            df['potential_return'] = df['investment_score'] * 10  # Estimated potential return %
            
            # Sort by investment score
            df = df.sort_values('investment_score', ascending=False)
            
            return df[['name', 'symbol', 'current_price', 'market_cap', 'price_change_percentage_24h',
                      f'price_change_percentage_{timeframe_days}d_in_currency', 'momentum_score',
                      'fundamentals_score', 'risk_score', 'investment_score', 'recommendation',
                      'potential_return']].head(20)
            
        except Exception as e:
            print(f"Error analyzing top performers: {e}")
            return pd.DataFrame()
    
    def analyze_shitcoins(self, max_market_cap: float = 1e8, min_volume: float = 1e5) -> pd.DataFrame:
        """Analyze promising small-cap coins (shitcoins) with high potential"""
        try:
            # Get coins with smaller market caps
            all_coins = []
            for page in range(1, 6):  # Get 5 pages of data
                url = "https://api.coingecko.com/api/v3/coins/markets"
                params = {
                    'vs_currency': 'usd',
                    'order': 'volume_desc',
                    'per_page': 100,
                    'page': page,
                    'sparkline': False,
                    'price_change_percentage': '7d,30d'
                }
                
                response = requests.get(url, params=params)
                if response.status_code == 429:
                    break
                    
                data = response.json()
                all_coins.extend(data)
            
            df = pd.DataFrame(all_coins)
            
            if df.empty:
                return df
            
            # Filter for shitcoins criteria
            df = df[
                (df['market_cap'] <= max_market_cap) & 
                (df['market_cap'] >= 1e6) &  # At least $1M market cap
                (df['total_volume'] >= min_volume) &  # Minimum trading volume
                (df['current_price'] > 0)
            ].copy()
            
            # Calculate shitcoin scores
            df['volatility_score'] = self._calculate_volatility_score(df)
            df['volume_score'] = self._calculate_volume_score(df)
            df['momentum_score'] = self._calculate_shitcoin_momentum(df)
            df['hype_score'] = self._calculate_hype_score(df)
            
            df['shitcoin_score'] = (df['volatility_score'] * 0.3 +
                                  df['volume_score'] * 0.25 +
                                  df['momentum_score'] * 0.25 +
                                  df['hype_score'] * 0.2)
            
            # Risk classification
            df['risk_level'] = df['shitcoin_score'].apply(self._get_risk_level)
            df['potential_return'] = df['shitcoin_score'] * 50  # High potential returns for shitcoins
            df['recommendation'] = df.apply(self._get_shitcoin_recommendation, axis=1)
            
            # Sort by shitcoin score
            df = df.sort_values('shitcoin_score', ascending=False)
            
            return df[['name', 'symbol', 'current_price', 'market_cap', 'total_volume',
                      'price_change_percentage_24h', 'price_change_percentage_7d_in_currency',
                      'price_change_percentage_30d_in_currency', 'volatility_score', 'volume_score',
                      'momentum_score', 'hype_score', 'shitcoin_score', 'risk_level',
                      'potential_return', 'recommendation']].head(25)
            
        except Exception as e:
            print(f"Error analyzing shitcoins: {e}")
            return pd.DataFrame()
    
    def get_investment_opportunities(self) -> Dict:
        """Get comprehensive investment opportunities"""
        try:
            # Analyze both categories
            top_performers = self.analyze_top_performers()
            shitcoins = self.analyze_shitcoins()
            
            # Get trending coins
            trending = self._get_trending_coins()
            
            # Market sentiment analysis
            market_sentiment = self._analyze_market_sentiment()
            
            return {
                'top_performers': top_performers,
                'shitcoins': shitcoins,
                'trending': trending,
                'market_sentiment': market_sentiment,
                'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
        except Exception as e:
            print(f"Error getting investment opportunities: {e}")
            return {
                'top_performers': pd.DataFrame(),
                'shitcoins': pd.DataFrame(),
                'trending': pd.DataFrame(),
                'market_sentiment': 'neutral',
                'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
    
    def _calculate_momentum_score(self, df: pd.DataFrame) -> pd.Series:
        """Calculate momentum score based on price movements"""
        try:
            price_change_24h = df['price_change_percentage_24h'].fillna(0)
            price_change_7d = df.get('price_change_percentage_7d_in_currency', pd.Series([0] * len(df))).fillna(0)
            price_change_30d = df.get('price_change_percentage_30d_in_currency', pd.Series([0] * len(df))).fillna(0)
            
            # Weighted momentum (recent performance weighted more)
            momentum = (price_change_24h * 0.5 + price_change_7d * 0.3 + price_change_30d * 0.2)
            
            # Normalize to 0-10 scale
            momentum_normalized = ((momentum + 100) / 200) * 10
            return momentum_normalized.clip(0, 10)
        except:
            return pd.Series([5.0] * len(df))
    
    def _calculate_fundamentals_score(self, df: pd.DataFrame) -> pd.Series:
        """Calculate fundamentals score based on market cap, volume, etc."""
        try:
            # Market cap score (higher is better for stability)
            market_cap_score = np.log10(df['market_cap']) - 8  # Normalize around $100M
            market_cap_score = market_cap_score.clip(0, 10)
            
            # Volume to market cap ratio (liquidity)
            volume_ratio = df['total_volume'] / df['market_cap']
            volume_score = (volume_ratio * 100).clip(0, 10)
            
            # Market cap rank (lower rank is better)
            rank_score = 10 - (df['market_cap_rank'].fillna(100) / 10)
            rank_score = rank_score.clip(0, 10)
            
            fundamentals = (market_cap_score * 0.4 + volume_score * 0.3 + rank_score * 0.3)
            return fundamentals.clip(0, 10)
        except:
            return pd.Series([5.0] * len(df))
    
    def _calculate_risk_score(self, df: pd.DataFrame) -> pd.Series:
        """Calculate risk score (higher is less risky)"""
        try:
            # Price stability (lower volatility = higher score)
            price_change_24h = abs(df['price_change_percentage_24h'].fillna(0))
            stability_score = 10 - (price_change_24h / 10).clip(0, 10)
            
            # Market cap size (larger = less risky)
            size_score = (np.log10(df['market_cap']) - 7).clip(0, 10)
            
            # Age/established factor (approximate from market cap rank)
            established_score = 10 - (df['market_cap_rank'].fillna(50) / 10)
            established_score = established_score.clip(0, 10)
            
            risk_score = (stability_score * 0.4 + size_score * 0.3 + established_score * 0.3)
            return risk_score.clip(0, 10)
        except:
            return pd.Series([5.0] * len(df))
    
    def _calculate_volatility_score(self, df: pd.DataFrame) -> pd.Series:
        """Calculate volatility score for shitcoins (higher volatility = higher score)"""
        try:
            price_change_24h = abs(df['price_change_percentage_24h'].fillna(0))
            price_change_7d = abs(df.get('price_change_percentage_7d_in_currency', pd.Series([0] * len(df))).fillna(0))
            
            volatility = (price_change_24h + price_change_7d) / 2
            volatility_score = (volatility / 20).clip(0, 10)  # Normalize to 0-10
            return volatility_score
        except:
            return pd.Series([5.0] * len(df))
    
    def _calculate_volume_score(self, df: pd.DataFrame) -> pd.Series:
        """Calculate volume score relative to market cap"""
        try:
            volume_ratio = df['total_volume'] / df['market_cap']
            volume_score = (volume_ratio * 20).clip(0, 10)  # Higher volume ratio = higher score
            return volume_score
        except:
            return pd.Series([5.0] * len(df))
    
    def _calculate_shitcoin_momentum(self, df: pd.DataFrame) -> pd.Series:
        """Calculate momentum specifically for shitcoins"""
        try:
            price_change_24h = df['price_change_percentage_24h'].fillna(0)
            price_change_7d = df.get('price_change_percentage_7d_in_currency', pd.Series([0] * len(df))).fillna(0)
            
            # For shitcoins, we want positive momentum but also consider recent spikes
            momentum = price_change_24h * 0.7 + price_change_7d * 0.3
            momentum_score = ((momentum + 50) / 100) * 10
            return momentum_score.clip(0, 10)
        except:
            return pd.Series([5.0] * len(df))
    
    def _calculate_hype_score(self, df: pd.DataFrame) -> pd.Series:
        """Calculate hype score based on volume and recent performance"""
        try:
            # Volume spike indicates hype
            volume_score = np.log10(df['total_volume']).fillna(0)
            volume_score = ((volume_score - 4) / 4).clip(0, 10)  # Normalize around $10K volume
            
            # Recent price action
            recent_change = df['price_change_percentage_24h'].fillna(0)
            hype_from_price = ((recent_change + 20) / 40) * 10
            hype_from_price = hype_from_price.clip(0, 10)
            
            hype_score = (volume_score * 0.6 + hype_from_price * 0.4)
            return hype_score.clip(0, 10)
        except:
            return pd.Series([5.0] * len(df))
    
    def _get_investment_recommendation(self, score: float) -> str:
        """Get investment recommendation based on score"""
        if score >= 8:
            return "STRONG BUY"
        elif score >= 6.5:
            return "BUY"
        elif score >= 5:
            return "HOLD"
        elif score >= 3.5:
            return "WEAK BUY"
        else:
            return "AVOID"
    
    def _get_risk_level(self, score: float) -> str:
        """Get risk level for shitcoins"""
        if score >= 8:
            return "EXTREME"
        elif score >= 6:
            return "HIGH"
        elif score >= 4:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _get_shitcoin_recommendation(self, row) -> str:
        """Get shitcoin recommendation"""
        score = row['shitcoin_score']
        volume = row['total_volume']
        
        if score >= 7 and volume >= 100000:
            return "HIGH POTENTIAL"
        elif score >= 5.5 and volume >= 50000:
            return "MODERATE POTENTIAL"
        elif score >= 4:
            return "SPECULATIVE"
        else:
            return "HIGH RISK"
    
    def _get_trending_coins(self) -> pd.DataFrame:
        """Get trending coins from CoinGecko"""
        try:
            url = "https://api.coingecko.com/api/v3/search/trending"
            response = requests.get(url)
            
            if response.status_code == 429:
                return pd.DataFrame()
            
            data = response.json()
            
            if 'coins' in data:
                trending_coins = []
                for coin in data['coins'][:10]:
                    coin_data = coin.get('item', {})
                    trending_coins.append({
                        'name': coin_data.get('name', 'Unknown'),
                        'symbol': coin_data.get('symbol', 'UNK'),
                        'market_cap_rank': coin_data.get('market_cap_rank', 999),
                        'trending_score': coin_data.get('score', 0)
                    })
                
                return pd.DataFrame(trending_coins)
            
            return pd.DataFrame()
            
        except Exception as e:
            print(f"Error getting trending coins: {e}")
            return pd.DataFrame()
    
    def _analyze_market_sentiment(self) -> str:
        """Analyze overall market sentiment"""
        try:
            # Get Bitcoin and major altcoins performance
            major_coins = self.crypto_api.get_market_data(['bitcoin', 'ethereum', 'binancecoin'])
            
            if major_coins.empty:
                return "neutral"
            
            avg_change = major_coins['price_change_percentage_24h'].mean()
            
            if avg_change > 5:
                return "very_bullish"
            elif avg_change > 2:
                return "bullish"
            elif avg_change > -2:
                return "neutral"
            elif avg_change > -5:
                return "bearish"
            else:
                return "very_bearish"
                
        except Exception as e:
            print(f"Error analyzing market sentiment: {e}")
            return "neutral"