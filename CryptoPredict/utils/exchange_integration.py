import streamlit as st
import requests
import hashlib
import hmac
import time
import base64
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

class ExchangeIntegration:
    """Base class for exchange integrations"""
    
    def __init__(self, api_key: str, api_secret: str, passphrase: Optional[str] = None):
        self.api_key = api_key
        self.api_secret = api_secret
        self.passphrase = passphrase
        self.base_url = ""
        self.name = ""
    
    def test_connection(self) -> Dict:
        """Test if API credentials are valid"""
        raise NotImplementedError
    
    def get_account_balance(self) -> Dict:
        """Get account balances"""
        raise NotImplementedError
    
    def get_portfolio_positions(self) -> List[Dict]:
        """Get current portfolio positions"""
        raise NotImplementedError
    
    def place_market_order(self, symbol: str, side: str, amount: float) -> Dict:
        """Place a market order"""
        raise NotImplementedError

class CoinbaseAdvancedIntegration(ExchangeIntegration):
    """Coinbase Advanced Trade API integration"""
    
    def __init__(self, api_key: str, api_secret: str):
        super().__init__(api_key, api_secret)
        self.base_url = "https://api.coinbase.com/api/v3/brokerage"
        self.name = "Coinbase"
    
    def _generate_signature(self, timestamp: str, method: str, path: str, body: str = "") -> str:
        """Generate API signature for Coinbase Advanced Trade"""
        message = timestamp + method + path + body
        signature = hmac.new(
            base64.b64decode(self.api_secret),
            message.encode('utf-8'),
            hashlib.sha256
        ).digest()
        return base64.b64encode(signature).decode()
    
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict:
        """Make authenticated API request"""
        timestamp = str(int(time.time()))
        path = f"/api/v3/brokerage{endpoint}"
        body = json.dumps(data) if data else ""
        
        signature = self._generate_signature(timestamp, method, path, body)
        
        headers = {
            'CB-ACCESS-KEY': self.api_key,
            'CB-ACCESS-SIGN': signature,
            'CB-ACCESS-TIMESTAMP': timestamp,
            'Content-Type': 'application/json'
        }
        
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method == "GET":
                response = requests.get(url, headers=headers)
            elif method == "POST":
                response = requests.post(url, headers=headers, json=data)
            
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": str(e)}
    
    def test_connection(self) -> Dict:
        """Test Coinbase API connection"""
        result = self._make_request("GET", "/accounts")
        if result["success"]:
            return {"success": True, "message": "Coinbase connection successful"}
        else:
            return {"success": False, "message": f"Connection failed: {result['error']}"}
    
    def get_account_balance(self) -> Dict:
        """Get Coinbase account balances"""
        result = self._make_request("GET", "/accounts")
        
        if not result["success"]:
            return {"success": False, "error": result["error"]}
        
        balances = {}
        for account in result["data"].get("accounts", []):
            currency = account.get("currency")
            available_balance = float(account.get("available_balance", {}).get("value", 0))
            
            if available_balance > 0:
                balances[currency] = {
                    "available": available_balance,
                    "currency": currency
                }
        
        return {"success": True, "balances": balances}
    
    def get_portfolio_positions(self) -> List[Dict]:
        """Get current Coinbase portfolio positions"""
        balance_result = self.get_account_balance()
        
        if not balance_result["success"]:
            return []
        
        positions = []
        for currency, balance_info in balance_result["balances"].items():
            if currency != "USD" and balance_info["available"] > 0:
                positions.append({
                    "symbol": currency,
                    "quantity": balance_info["available"],
                    "currency": currency
                })
        
        return positions
    
    def place_market_order(self, symbol: str, side: str, amount: float) -> Dict:
        """Place market order on Coinbase"""
        # Convert symbol format (BTC -> BTC-USD)
        product_id = f"{symbol.upper()}-USD"
        
        order_data = {
            "client_order_id": f"crypto_monitor_{int(time.time())}",
            "product_id": product_id,
            "side": side.upper(),
            "order_configuration": {
                "market_market_ioc": {
                    "quote_size" if side.upper() == "BUY" else "base_size": str(amount)
                }
            }
        }
        
        result = self._make_request("POST", "/orders", order_data)
        
        if result["success"]:
            return {
                "success": True,
                "order_id": result["data"].get("order_id"),
                "message": f"Market {side} order placed successfully"
            }
        else:
            return {"success": False, "error": result["error"]}

class CryptoComIntegration(ExchangeIntegration):
    """Crypto.com Exchange API integration"""
    
    def __init__(self, api_key: str, api_secret: str):
        super().__init__(api_key, api_secret)
        self.base_url = "https://api.crypto.com/v2"
        self.name = "Crypto.com"
    
    def _generate_signature(self, params: Dict) -> str:
        """Generate API signature for Crypto.com"""
        param_string = ""
        for key in sorted(params.keys()):
            param_string += key + str(params[key])
        
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            param_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return signature
    
    def _make_request(self, method: str, params: Dict) -> Dict:
        """Make authenticated API request to Crypto.com"""
        params.update({
            "api_key": self.api_key,
            "nonce": int(time.time() * 1000)
        })
        
        params["sig"] = self._generate_signature(params)
        
        try:
            response = requests.post(f"{self.base_url}/{method}", json=params)
            response.raise_for_status()
            
            result = response.json()
            if result.get("code") == 0:
                return {"success": True, "data": result.get("result", {})}
            else:
                return {"success": False, "error": result.get("message", "Unknown error")}
        
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": str(e)}
    
    def test_connection(self) -> Dict:
        """Test Crypto.com API connection"""
        result = self._make_request("private/get-account-summary", {})
        if result["success"]:
            return {"success": True, "message": "Crypto.com connection successful"}
        else:
            return {"success": False, "message": f"Connection failed: {result['error']}"}
    
    def get_account_balance(self) -> Dict:
        """Get Crypto.com account balances"""
        result = self._make_request("private/get-account-summary", {})
        
        if not result["success"]:
            return {"success": False, "error": result["error"]}
        
        balances = {}
        for account in result["data"].get("accounts", []):
            currency = account.get("currency")
            available_balance = float(account.get("available", 0))
            
            if available_balance > 0:
                balances[currency] = {
                    "available": available_balance,
                    "currency": currency
                }
        
        return {"success": True, "balances": balances}
    
    def get_portfolio_positions(self) -> List[Dict]:
        """Get current Crypto.com portfolio positions"""
        balance_result = self.get_account_balance()
        
        if not balance_result["success"]:
            return []
        
        positions = []
        for currency, balance_info in balance_result["balances"].items():
            if currency != "USD" and balance_info["available"] > 0:
                positions.append({
                    "symbol": currency,
                    "quantity": balance_info["available"],
                    "currency": currency
                })
        
        return positions
    
    def place_market_order(self, symbol: str, side: str, amount: float) -> Dict:
        """Place market order on Crypto.com"""
        instrument_name = f"{symbol.upper()}_USD"
        
        order_params = {
            "instrument_name": instrument_name,
            "side": side.upper(),
            "type": "MARKET"
        }
        
        if side.upper() == "BUY":
            order_params["notional"] = amount  # Buy with USD amount
        else:
            order_params["quantity"] = amount  # Sell specific quantity
        
        result = self._make_request("private/create-order", order_params)
        
        if result["success"]:
            return {
                "success": True,
                "order_id": result["data"].get("order_id"),
                "message": f"Market {side} order placed successfully"
            }
        else:
            return {"success": False, "error": result["error"]}

class ExchangeManager:
    """Manage multiple exchange integrations"""
    
    def __init__(self, username: Optional[str] = None):
        self.username = username
        self.exchanges = {}
        self.load_exchange_credentials()
    
    def load_exchange_credentials(self):
        """Load saved exchange credentials for user"""
        if not self.username:
            return
        
        try:
            from utils.auth import AuthManager
            auth_manager = AuthManager()
            user_dir = auth_manager.get_user_data_path(self.username)
            
            credentials_file = f"{user_dir}/exchange_credentials.json"
            
            with open(credentials_file, 'r') as f:
                credentials = json.load(f)
            
            # Initialize exchange connections
            if "coinbase" in credentials:
                creds = credentials["coinbase"]
                self.exchanges["coinbase"] = CoinbaseAdvancedIntegration(
                    creds["api_key"], 
                    creds["api_secret"]
                )
            
            if "crypto_com" in credentials:
                creds = credentials["crypto_com"]
                self.exchanges["crypto_com"] = CryptoComIntegration(
                    creds["api_key"],
                    creds["api_secret"]
                )
        
        except FileNotFoundError:
            pass  # No credentials saved yet
        except Exception as e:
            st.error(f"Error loading exchange credentials: {str(e)}")
    
    def save_exchange_credentials(self, exchange_name: str, api_key: str, api_secret: str, passphrase: Optional[str] = None):
        """Save exchange credentials securely"""
        if not self.username:
            return False
        
        try:
            from utils.auth import AuthManager
            auth_manager = AuthManager()
            user_dir = auth_manager.get_user_data_path(self.username)
            
            credentials_file = f"{user_dir}/exchange_credentials.json"
            
            # Load existing credentials
            try:
                with open(credentials_file, 'r') as f:
                    credentials = json.load(f)
            except FileNotFoundError:
                credentials = {}
            
            # Add new credentials
            credentials[exchange_name] = {
                "api_key": api_key,
                "api_secret": api_secret
            }
            
            if passphrase:
                credentials[exchange_name]["passphrase"] = passphrase
            
            # Save credentials
            with open(credentials_file, 'w') as f:
                json.dump(credentials, f, indent=2)
            
            # Initialize exchange connection
            if exchange_name == "coinbase":
                self.exchanges["coinbase"] = CoinbaseAdvancedIntegration(api_key, api_secret)
            elif exchange_name == "crypto_com":
                self.exchanges["crypto_com"] = CryptoComIntegration(api_key, api_secret)
            
            return True
        
        except Exception as e:
            st.error(f"Error saving credentials: {str(e)}")
            return False
    
    def test_exchange_connection(self, exchange_name: str) -> Dict:
        """Test connection to specific exchange"""
        if exchange_name not in self.exchanges:
            return {"success": False, "message": "Exchange not configured"}
        
        return self.exchanges[exchange_name].test_connection()
    
    def get_all_balances(self) -> Dict:
        """Get balances from all connected exchanges"""
        all_balances = {}
        
        for exchange_name, exchange in self.exchanges.items():
            try:
                result = exchange.get_account_balance()
                if result["success"]:
                    all_balances[exchange_name] = result["balances"]
                else:
                    all_balances[exchange_name] = {"error": result["error"]}
            except Exception as e:
                all_balances[exchange_name] = {"error": str(e)}
        
        return all_balances
    
    def get_all_positions(self) -> Dict:
        """Get positions from all connected exchanges"""
        all_positions = {}
        
        for exchange_name, exchange in self.exchanges.items():
            try:
                positions = exchange.get_portfolio_positions()
                all_positions[exchange_name] = positions
            except Exception as e:
                all_positions[exchange_name] = {"error": str(e)}
        
        return all_positions
    
    def place_order_on_exchange(self, exchange_name: str, symbol: str, side: str, amount: float) -> Dict:
        """Place order on specific exchange"""
        if exchange_name not in self.exchanges:
            return {"success": False, "error": "Exchange not configured"}
        
        try:
            return self.exchanges[exchange_name].place_market_order(symbol, side, amount)
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def remove_exchange(self, exchange_name: str) -> bool:
        """Remove exchange connection and credentials"""
        try:
            # Remove from active exchanges
            if exchange_name in self.exchanges:
                del self.exchanges[exchange_name]
            
            # Remove from saved credentials
            if self.username:
                from utils.auth import AuthManager
                auth_manager = AuthManager()
                user_dir = auth_manager.get_user_data_path(self.username)
                credentials_file = f"{user_dir}/exchange_credentials.json"
                
                try:
                    with open(credentials_file, 'r') as f:
                        credentials = json.load(f)
                    
                    if exchange_name in credentials:
                        del credentials[exchange_name]
                    
                    with open(credentials_file, 'w') as f:
                        json.dump(credentials, f, indent=2)
                except FileNotFoundError:
                    pass
            
            return True
        
        except Exception as e:
            st.error(f"Error removing exchange: {str(e)}")
            return False