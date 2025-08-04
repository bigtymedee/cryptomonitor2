import pandas as pd
import numpy as np
from datetime import datetime

class TechnicalAnalysis:
    def __init__(self):
        pass
    
    def calculate_sma(self, data, window):
        """Calculate Simple Moving Average"""
        return data.rolling(window=window).mean()
    
    def calculate_ema(self, data, window):
        """Calculate Exponential Moving Average"""
        return data.ewm(span=window).mean()
    
    def calculate_rsi(self, data, window=14):
        """Calculate Relative Strength Index"""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def calculate_macd(self, data, fast=12, slow=26, signal=9):
        """Calculate MACD (Moving Average Convergence Divergence)"""
        ema_fast = self.calculate_ema(data, fast)
        ema_slow = self.calculate_ema(data, slow)
        macd = ema_fast - ema_slow
        macd_signal = self.calculate_ema(macd, signal)
        macd_histogram = macd - macd_signal
        
        return macd, macd_signal, macd_histogram
    
    def calculate_bollinger_bands(self, data, window=20, num_std=2):
        """Calculate Bollinger Bands"""
        sma = self.calculate_sma(data, window)
        std = data.rolling(window=window).std()
        upper_band = sma + (std * num_std)
        lower_band = sma - (std * num_std)
        
        return upper_band, sma, lower_band
    
    def calculate_indicators(self, df):
        """Calculate all technical indicators for a price dataframe"""
        if df.empty or 'price' not in df.columns:
            return pd.DataFrame()
        
        result = df[['timestamp']].copy()
        prices = df['price']
        
        # Moving Averages
        result['sma_10'] = self.calculate_sma(prices, 10)
        result['sma_20'] = self.calculate_sma(prices, 20)
        result['sma_50'] = self.calculate_sma(prices, 50)
        result['ema_12'] = self.calculate_ema(prices, 12)
        result['ema_26'] = self.calculate_ema(prices, 26)
        
        # RSI
        result['rsi'] = self.calculate_rsi(prices, 14)
        
        # MACD
        macd, macd_signal, macd_histogram = self.calculate_macd(prices)
        result['macd'] = macd
        result['macd_signal'] = macd_signal
        result['macd_histogram'] = macd_histogram
        
        # Bollinger Bands
        bb_upper, bb_middle, bb_lower = self.calculate_bollinger_bands(prices)
        result['bb_upper'] = bb_upper
        result['bb_middle'] = bb_middle
        result['bb_lower'] = bb_lower
        
        # Price momentum
        result['price_change_1d'] = prices.pct_change(1) * 100
        result['price_change_7d'] = prices.pct_change(7) * 100
        
        return result
    
    def generate_signals(self, df):
        """Generate buy/sell signals based on technical indicators"""
        if df.empty or 'price' not in df.columns:
            return pd.DataFrame()
        
        indicators = self.calculate_indicators(df)
        signals = df[['timestamp', 'price']].copy()
        
        # Initialize signal columns
        signals['signal'] = 'HOLD'
        signals['signal_strength'] = 0.0
        signals['signal_reasons'] = ''
        
        if indicators.empty:
            return signals
        
        # Merge indicators
        for col in indicators.columns:
            if col != 'timestamp':
                signals[col] = indicators[col]
        
        # Generate signals based on multiple indicators
        for i in range(len(signals)):
            buy_signals = 0
            sell_signals = 0
            reasons = []
            
            # RSI signals
            if pd.notna(signals.loc[i, 'rsi']):
                rsi = signals.loc[i, 'rsi']
                if rsi < 30:
                    buy_signals += 2
                    reasons.append("RSI oversold")
                elif rsi > 70:
                    sell_signals += 2
                    reasons.append("RSI overbought")
            
            # MACD signals
            if (pd.notna(signals.loc[i, 'macd']) and 
                pd.notna(signals.loc[i, 'macd_signal'])):
                
                macd = signals.loc[i, 'macd']
                macd_signal = signals.loc[i, 'macd_signal']
                
                if macd > macd_signal:
                    buy_signals += 1
                    reasons.append("MACD bullish")
                else:
                    sell_signals += 1
                    reasons.append("MACD bearish")
            
            # Moving Average signals
            if (pd.notna(signals.loc[i, 'sma_10']) and 
                pd.notna(signals.loc[i, 'sma_20'])):
                
                price = signals.loc[i, 'price']
                sma_10 = signals.loc[i, 'sma_10']
                sma_20 = signals.loc[i, 'sma_20']
                
                if price > sma_10 > sma_20:
                    buy_signals += 1
                    reasons.append("Price above MAs")
                elif price < sma_10 < sma_20:
                    sell_signals += 1
                    reasons.append("Price below MAs")
            
            # Bollinger Bands signals
            if (pd.notna(signals.loc[i, 'bb_upper']) and 
                pd.notna(signals.loc[i, 'bb_lower'])):
                
                price = signals.loc[i, 'price']
                bb_upper = signals.loc[i, 'bb_upper']
                bb_lower = signals.loc[i, 'bb_lower']
                
                if price <= bb_lower:
                    buy_signals += 1
                    reasons.append("Price at lower BB")
                elif price >= bb_upper:
                    sell_signals += 1
                    reasons.append("Price at upper BB")
            
            # Determine final signal
            net_signal = buy_signals - sell_signals
            signal_strength = abs(net_signal) / max(buy_signals + sell_signals, 1)
            
            if net_signal > 0:
                signals.loc[i, 'signal'] = 'BUY'
            elif net_signal < 0:
                signals.loc[i, 'signal'] = 'SELL'
            else:
                signals.loc[i, 'signal'] = 'HOLD'
            
            signals.loc[i, 'signal_strength'] = signal_strength
            signals.loc[i, 'signal_reasons'] = "; ".join(reasons)
        
        return signals[['timestamp', 'signal', 'signal_strength', 'signal_reasons']]
    
    def calculate_support_resistance(self, df, window=20):
        """Calculate support and resistance levels"""
        if df.empty or 'price' not in df.columns:
            return pd.DataFrame()
        
        prices = df['price']
        
        # Find local minima and maxima
        highs = prices.rolling(window=window, center=True).max()
        lows = prices.rolling(window=window, center=True).min()
        
        support_levels = []
        resistance_levels = []
        
        # Identify support and resistance points
        for i in range(window, len(prices) - window):
            if prices.iloc[i] == lows.iloc[i]:
                support_levels.append({
                    'timestamp': df.iloc[i]['timestamp'],
                    'level': prices.iloc[i],
                    'type': 'support'
                })
            elif prices.iloc[i] == highs.iloc[i]:
                resistance_levels.append({
                    'timestamp': df.iloc[i]['timestamp'],
                    'level': prices.iloc[i],
                    'type': 'resistance'
                })
        
        # Combine and return
        levels = support_levels + resistance_levels
        return pd.DataFrame(levels)
    
    def get_market_sentiment(self, signals_df):
        """Analyze overall market sentiment from signals"""
        if signals_df.empty:
            return "NEUTRAL"
        
        recent_signals = signals_df.tail(10)  # Last 10 signals
        
        buy_count = len(recent_signals[recent_signals['signal'] == 'BUY'])
        sell_count = len(recent_signals[recent_signals['signal'] == 'SELL'])
        
        if buy_count > sell_count * 1.5:
            return "BULLISH"
        elif sell_count > buy_count * 1.5:
            return "BEARISH"
        else:
            return "NEUTRAL"
