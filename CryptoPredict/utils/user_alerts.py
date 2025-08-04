from datetime import datetime
from utils.auth import AuthManager
import streamlit as st

class UserAlertSystem:
    """Alert system that saves data to user-specific files"""
    
    def __init__(self, username=None):
        self.username = username
        self.auth_manager = AuthManager()
        self.is_demo = getattr(st.session_state, 'demo_mode', False)
        
        if not self.is_demo and username:
            self.load_from_file()
        else:
            self.init_demo_data()
    
    def init_demo_data(self):
        """Initialize demo alerts data"""
        if 'demo_alerts' not in st.session_state:
            st.session_state.demo_alerts = {
                "active_alerts": [],
                "triggered_alerts": []
            }
        self.data = st.session_state.demo_alerts
    
    def load_from_file(self):
        """Load alerts data from user file"""
        if self.username:
            self.data = self.auth_manager.load_user_alerts(self.username)
        else:
            self.init_demo_data()
    
    def save_to_file(self):
        """Save alerts data to user file"""
        if not self.is_demo and self.username:
            # Convert datetime objects to strings for JSON serialization
            save_data = self.data.copy()
            for alert_list in ['active_alerts', 'triggered_alerts']:
                if alert_list in save_data:
                    for alert in save_data[alert_list]:
                        if 'created_at' in alert and isinstance(alert['created_at'], datetime):
                            alert['created_at'] = alert['created_at'].isoformat()
                        if 'triggered_at' in alert and isinstance(alert['triggered_at'], datetime):
                            alert['triggered_at'] = alert['triggered_at'].isoformat()
            
            self.auth_manager.save_user_alerts(self.username, save_data)
        else:
            st.session_state.demo_alerts = self.data
    
    def create_alert(self, symbol: str, alert_type: str, condition: str, value: float, message: str = ""):
        """Create a new price alert"""
        alert = {
            'id': f"{symbol}_{alert_type}_{datetime.now().timestamp()}",
            'symbol': symbol.upper(),
            'alert_type': alert_type,  # 'price', 'percentage', 'volume'
            'condition': condition,    # 'above', 'below'
            'value': value,
            'message': message,
            'created_at': datetime.now(),
            'active': True
        }
        
        if 'active_alerts' not in self.data:
            self.data['active_alerts'] = []
        
        self.data['active_alerts'].append(alert)
        self.save_to_file()
        return alert['id']
    
    def check_alerts(self, current_prices: dict):
        """Check if any alerts should be triggered"""
        if 'active_alerts' not in self.data:
            return []
        
        triggered = []
        remaining_alerts = []
        
        for alert in self.data['active_alerts']:
            if not alert.get('active', True):
                remaining_alerts.append(alert)
                continue
            
            symbol = alert['symbol'].lower()
            if symbol not in current_prices:
                remaining_alerts.append(alert)
                continue
            
            current_price = current_prices[symbol]
            should_trigger = False
            
            if alert['alert_type'] == 'price':
                if alert['condition'] == 'above' and current_price >= alert['value']:
                    should_trigger = True
                elif alert['condition'] == 'below' and current_price <= alert['value']:
                    should_trigger = True
            
            if should_trigger:
                alert['triggered_at'] = datetime.now()
                alert['triggered_price'] = current_price
                alert['active'] = False
                triggered.append(alert)
                
                # Move to triggered alerts
                if 'triggered_alerts' not in self.data:
                    self.data['triggered_alerts'] = []
                self.data['triggered_alerts'].append(alert)
            else:
                remaining_alerts.append(alert)
        
        # Update active alerts list
        self.data['active_alerts'] = remaining_alerts
        
        if triggered:
            self.save_to_file()
        
        return triggered
    
    def get_active_alerts(self):
        """Get all active alerts"""
        return self.data.get('active_alerts', [])
    
    def get_triggered_alerts(self):
        """Get recently triggered alerts"""
        return self.data.get('triggered_alerts', [])
    
    def delete_alert(self, alert_id: str):
        """Delete an alert by ID"""
        # Remove from active alerts
        if 'active_alerts' in self.data:
            self.data['active_alerts'] = [
                alert for alert in self.data['active_alerts'] 
                if alert.get('id') != alert_id
            ]
        
        # Remove from triggered alerts
        if 'triggered_alerts' in self.data:
            self.data['triggered_alerts'] = [
                alert for alert in self.data['triggered_alerts'] 
                if alert.get('id') != alert_id
            ]
        
        self.save_to_file()
    
    def clear_triggered_alerts(self):
        """Clear all triggered alerts"""
        self.data['triggered_alerts'] = []
        self.save_to_file()