from datetime import datetime
from typing import List, Dict, Any

class AlertSystem:
    def __init__(self):
        self.active_alerts = []
        self.triggered_alerts = []
    
    def add_alert(self, coin_id: str, alert_type: str, threshold: float):
        """Add a new price alert"""
        alert = {
            'id': len(self.active_alerts),
            'coin': coin_id,
            'type': alert_type,
            'threshold': threshold,
            'created_at': datetime.now(),
            'triggered': False
        }
        
        self.active_alerts.append(alert)
        return alert['id']
    
    def remove_alert(self, alert_index: int):
        """Remove an active alert"""
        if 0 <= alert_index < len(self.active_alerts):
            removed_alert = self.active_alerts.pop(alert_index)
            return removed_alert
        return None
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get all active alerts"""
        return self.active_alerts.copy()
    
    def get_triggered_alerts(self) -> List[Dict[str, Any]]:
        """Get all triggered alerts"""
        return self.triggered_alerts.copy()
    
    def check_alert(self, alert: Dict[str, Any], current_price: float, 
                   price_change_24h: float = None) -> bool:
        """Check if an alert should be triggered"""
        alert_type = alert['type']
        threshold = alert['threshold']
        
        triggered = False
        
        if alert_type == "Price Above" and current_price >= threshold:
            triggered = True
        elif alert_type == "Price Below" and current_price <= threshold:
            triggered = True
        elif alert_type == "% Change Above" and price_change_24h and price_change_24h >= threshold:
            triggered = True
        elif alert_type == "% Change Below" and price_change_24h and price_change_24h <= threshold:
            triggered = True
        
        if triggered and not alert.get('triggered', False):
            # Mark as triggered and move to triggered alerts
            alert['triggered'] = True
            alert['triggered_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            alert['triggered_price'] = current_price
            
            # Add to triggered alerts
            self.triggered_alerts.append(alert.copy())
            
            return True
        
        return False
    
    def check_all_alerts(self, market_data) -> List[Dict[str, Any]]:
        """Check all active alerts against current market data"""
        new_triggered_alerts = []
        
        # Convert market_data to dict for easier lookup
        if hasattr(market_data, 'to_dict'):
            market_dict = {}
            for _, row in market_data.iterrows():
                market_dict[row['id']] = {
                    'current_price': row['current_price'],
                    'price_change_percentage_24h': row.get('price_change_percentage_24h', 0)
                }
        else:
            market_dict = market_data
        
        # Check each active alert
        alerts_to_remove = []
        for i, alert in enumerate(self.active_alerts):
            coin_id = alert['coin']
            
            if coin_id in market_dict:
                coin_data = market_dict[coin_id]
                current_price = coin_data['current_price']
                price_change_24h = coin_data.get('price_change_percentage_24h')
                
                if self.check_alert(alert, current_price, price_change_24h):
                    new_triggered_alerts.append(alert)
                    alerts_to_remove.append(i)
        
        # Remove triggered alerts from active list (in reverse order to maintain indices)
        for i in reversed(alerts_to_remove):
            self.active_alerts.pop(i)
        
        return new_triggered_alerts
    
    def get_alert_summary(self) -> Dict[str, int]:
        """Get summary of alert statistics"""
        return {
            'active_alerts': len(self.active_alerts),
            'triggered_alerts': len(self.triggered_alerts),
            'total_alerts_created': len(self.active_alerts) + len(self.triggered_alerts)
        }
    
    def clear_triggered_alerts(self):
        """Clear all triggered alerts"""
        self.triggered_alerts.clear()
    
    def clear_all_alerts(self):
        """Clear all alerts (active and triggered)"""
        self.active_alerts.clear()
        self.triggered_alerts.clear()
    
    def get_alerts_for_coin(self, coin_id: str) -> List[Dict[str, Any]]:
        """Get all alerts for a specific coin"""
        coin_alerts = []
        
        # Active alerts
        for alert in self.active_alerts:
            if alert['coin'] == coin_id:
                coin_alerts.append({**alert, 'status': 'active'})
        
        # Triggered alerts
        for alert in self.triggered_alerts:
            if alert['coin'] == coin_id:
                coin_alerts.append({**alert, 'status': 'triggered'})
        
        return coin_alerts
    
    def update_alert(self, alert_index: int, new_threshold: float) -> bool:
        """Update an existing alert's threshold"""
        if 0 <= alert_index < len(self.active_alerts):
            self.active_alerts[alert_index]['threshold'] = new_threshold
            self.active_alerts[alert_index]['updated_at'] = datetime.now()
            return True
        return False
    
    def get_alert_types(self) -> List[str]:
        """Get all available alert types"""
        return [
            "Price Above",
            "Price Below", 
            "% Change Above",
            "% Change Below"
        ]
