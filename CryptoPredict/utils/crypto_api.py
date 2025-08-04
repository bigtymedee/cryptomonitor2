import requests
import pandas as pd
import time
from datetime import datetime, timedelta
import os

class CryptoAPI:
    def __init__(self):
        self.base_url = "https://api.coingecko.com/api/v3"
        self.session = requests.Session()
        # Add rate limiting
        self.last_request_time = 0
        self.min_request_interval = 1.1  # CoinGecko free tier: ~50 requests/minute
    
    def _rate_limit(self):
        """Ensure we don't exceed API rate limits"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()
    
    def _make_request(self, endpoint, params=None):
        """Make API request with error handling and rate limiting"""
        self._rate_limit()
        
        try:
            url = f"{self.base_url}{endpoint}"
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API request failed: {e}")
            return None
    
    def get_market_data(self, coin_ids):
        """Get current market data for specified coins"""
        if not coin_ids:
            return pd.DataFrame()
        
        ids_str = ",".join(coin_ids)
        endpoint = "/coins/markets"
        params = {
            "vs_currency": "usd",
            "ids": ids_str,
            "order": "market_cap_desc",
            "per_page": len(coin_ids),
            "page": 1,
            "sparkline": False,
            "price_change_percentage": "24h"
        }
        
        data = self._make_request(endpoint, params)
        
        if data:
            df = pd.DataFrame(data)
            return df
        else:
            return pd.DataFrame()
    
    def get_historical_data(self, coin_id, days=30):
        """Get historical price data for a specific coin"""
        endpoint = f"/coins/{coin_id}/market_chart"
        params = {
            "vs_currency": "usd",
            "days": days,
            "interval": "daily" if days > 1 else "hourly"
        }
        
        data = self._make_request(endpoint, params)
        
        if data and "prices" in data:
            prices = data["prices"]
            df = pd.DataFrame(prices)
            if not df.empty and df.shape[1] >= 2:
                df.columns = ["timestamp", "price"]
                df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
                return df.sort_values("timestamp").reset_index(drop=True)
            else:
                return pd.DataFrame()
        else:
            return pd.DataFrame()
    
    def get_current_price(self, coin_id):
        """Get current price for a single coin"""
        endpoint = "/simple/price"
        params = {
            "ids": coin_id,
            "vs_currencies": "usd"
        }
        
        data = self._make_request(endpoint, params)
        
        if data and coin_id in data:
            return data[coin_id]["usd"]
        else:
            return None
    
    def get_trending_coins(self):
        """Get trending coins"""
        endpoint = "/search/trending"
        data = self._make_request(endpoint)
        
        if data and "coins" in data:
            trending = []
            for coin in data["coins"][:10]:  # Top 10 trending
                trending.append({
                    "id": coin["item"]["id"],
                    "name": coin["item"]["name"],
                    "symbol": coin["item"]["symbol"],
                    "market_cap_rank": coin["item"]["market_cap_rank"]
                })
            return pd.DataFrame(trending)
        else:
            return pd.DataFrame()
    
    def get_global_market_data(self):
        """Get global cryptocurrency market data"""
        endpoint = "/global"
        data = self._make_request(endpoint)
        
        if data and "data" in data:
            global_data = data["data"]
            return {
                "total_market_cap_usd": global_data.get("total_market_cap", {}).get("usd", 0),
                "total_volume_usd": global_data.get("total_volume", {}).get("usd", 0),
                "bitcoin_dominance": global_data.get("market_cap_percentage", {}).get("btc", 0),
                "active_cryptocurrencies": global_data.get("active_cryptocurrencies", 0),
                "markets": global_data.get("markets", 0)
            }
        else:
            return {}
    
    def search_coins(self, query):
        """Search for coins by name or symbol"""
        endpoint = "/search"
        params = {"query": query}
        
        data = self._make_request(endpoint, params)
        
        if data and "coins" in data:
            results = []
            for coin in data["coins"][:20]:  # Top 20 results
                results.append({
                    "id": coin["id"],
                    "name": coin["name"],
                    "symbol": coin["symbol"],
                    "market_cap_rank": coin.get("market_cap_rank")
                })
            return pd.DataFrame(results)
        else:
            return pd.DataFrame()
    
    def get_coin_platforms(self, coin_id):
        """Get trading platforms where a coin is available"""
        try:
            endpoint = f"/coins/{coin_id}"
            data = self._make_request(endpoint)
            
            if data:
                platforms = []
                seen_markets = set()
                
                # Extract platform information from tickers
                if 'tickers' in data:
                    for ticker in data['tickers'][:10]:  # Top 10 exchanges
                        market = ticker.get('market', {})
                        market_name = market.get('name', '')
                        if market_name and market_name not in seen_markets:
                            platforms.append({
                                'name': market_name,
                                'identifier': market.get('identifier', ''),
                                'trade_url': market.get('trade_url', ''),
                                'trust_score': ticker.get('trust_score', 'unknown'),
                                'volume_usd': ticker.get('converted_volume', {}).get('usd', 0)
                            })
                            seen_markets.add(market_name)
                
                # Add common major exchanges for popular coins
                major_exchanges = self._get_major_exchanges_for_coin(coin_id)
                for exchange in major_exchanges:
                    if exchange['name'] not in seen_markets:
                        platforms.append(exchange)
                
                return platforms[:8]  # Return top 8 platforms
            return []
        except Exception as e:
            print(f"Error getting platforms for {coin_id}: {e}")
            return self._get_major_exchanges_for_coin(coin_id)
    
    def _get_major_exchanges_for_coin(self, coin_id):
        """Get major exchanges that typically list popular coins"""
        # Common major exchanges
        major_exchanges = [
            {'name': 'Binance', 'identifier': 'binance', 'trust_score': 'green'},
            {'name': 'Coinbase Pro', 'identifier': 'gdax', 'trust_score': 'green'},
            {'name': 'Kraken', 'identifier': 'kraken', 'trust_score': 'green'},
            {'name': 'KuCoin', 'identifier': 'kucoin', 'trust_score': 'green'},
            {'name': 'Huobi Global', 'identifier': 'huobi', 'trust_score': 'yellow'},
            {'name': 'Gate.io', 'identifier': 'gate', 'trust_score': 'yellow'},
            {'name': 'OKX', 'identifier': 'okex', 'trust_score': 'green'},
            {'name': 'Bybit', 'identifier': 'bybit_spot', 'trust_score': 'green'}
        ]
        
        # For major coins, assume they're on most major exchanges
        major_coins = ['bitcoin', 'ethereum', 'cardano', 'solana', 'chainlink', 
                      'polkadot', 'binancecoin', 'ripple', 'dogecoin', 'litecoin']
        
        if coin_id in major_coins:
            return major_exchanges
        else:
            # For smaller coins, return subset focusing on exchanges with broader listings
            return [
                {'name': 'Binance', 'identifier': 'binance', 'trust_score': 'green'},
                {'name': 'KuCoin', 'identifier': 'kucoin', 'trust_score': 'green'},
                {'name': 'Gate.io', 'identifier': 'gate', 'trust_score': 'yellow'},
                {'name': 'Uniswap V3', 'identifier': 'uniswap_v3', 'trust_score': 'green'},
                {'name': 'PancakeSwap V2', 'identifier': 'pancakeswap_v2', 'trust_score': 'yellow'}
            ]
