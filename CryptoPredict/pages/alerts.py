import streamlit as st
import pandas as pd
from datetime import datetime

def show_alerts(crypto_api, alerts, selected_coins):
    """Display alerts management interface"""
    
    st.header("🔔 Price Alerts & Notifications")
    
    # Alert creation section
    st.subheader("➕ Create New Alert")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Alert Configuration**")
        
        # Coin selection
        alert_coin = st.selectbox(
            "Select Cryptocurrency:",
            selected_coins,
            format_func=lambda x: x.replace('-', ' ').title(),
            help="Choose the cryptocurrency to monitor"
        )
        
        # Alert type selection
        alert_type = st.selectbox(
            "Alert Type:",
            ["Price Above", "Price Below", "% Change Above", "% Change Below"],
            help="Choose the type of price movement to monitor"
        )
        
        # Threshold input
        if alert_type in ["Price Above", "Price Below"]:
            threshold_label = "Price Threshold (USD):"
            threshold_help = "Set the price level that will trigger the alert"
            default_threshold = 1.0
        else:
            threshold_label = "Percentage Change Threshold (%):"
            threshold_help = "Set the percentage change that will trigger the alert (e.g., 10 for +10%)"
            default_threshold = 5.0
        
        threshold = st.number_input(
            threshold_label,
            min_value=0.01,
            value=default_threshold,
            step=0.01,
            help=threshold_help
        )
    
    with col2:
        st.write("**Current Market Data**")
        
        if alert_coin:
            try:
                # Get current price for reference
                current_data = crypto_api.get_market_data([alert_coin])
                
                if not current_data.empty:
                    coin_info = current_data.iloc[0]
                    current_price = coin_info['current_price']
                    change_24h = coin_info['price_change_percentage_24h']
                    
                    st.metric(
                        f"{coin_info['name']} Price",
                        f"${current_price:.4f}",
                        delta=f"{change_24h:.2f}%"
                    )
                    
                    # Show alert context
                    if alert_type == "Price Above" and threshold <= current_price:
                        st.warning("⚠️ Alert threshold is below current price")
                    elif alert_type == "Price Below" and threshold >= current_price:
                        st.warning("⚠️ Alert threshold is above current price")
                    elif alert_type == "% Change Above" and threshold <= abs(change_24h):
                        st.info("ℹ️ Current 24h change already exceeds threshold")
                    elif alert_type == "% Change Below" and change_24h <= -threshold:
                        st.info("ℹ️ Current 24h change already below threshold")
                    else:
                        st.success("✅ Alert configuration looks good")
                else:
                    st.error("Unable to fetch current market data")
                    
            except Exception as e:
                st.error(f"Error fetching market data: {str(e)}")
    
    # Create alert button
    if st.button("🔔 Create Alert", type="primary"):
        if alert_coin and threshold > 0:
            try:
                alert_id = alerts.add_alert(alert_coin, alert_type, threshold)
                st.success(f"✅ Alert created successfully! (ID: {alert_id})")
                st.success(f"You'll be notified when {alert_coin.replace('-', ' ').title()} {alert_type.lower()} {threshold}")
                st.rerun()
            except Exception as e:
                st.error(f"Failed to create alert: {str(e)}")
        else:
            st.error("Please fill in all required fields")
    
    st.markdown("---")
    
    # Active alerts section
    st.subheader("🔕 Active Alerts")
    
    active_alerts = alerts.get_active_alerts()
    
    if active_alerts:
        # Check alerts against current market data
        try:
            # Get current market data for all coins with active alerts
            alert_coins = list(set([alert['coin'] for alert in active_alerts]))
            market_data = crypto_api.get_market_data(alert_coins)
            
            # Check all alerts
            newly_triggered = alerts.check_all_alerts(market_data)
            
            if newly_triggered:
                st.success(f"🚨 {len(newly_triggered)} alert(s) were just triggered!")
                for alert in newly_triggered:
                    st.info(f"🔔 {alert['coin'].replace('-', ' ').title()}: {alert['type']} {alert['threshold']}")
        
        except Exception as e:
            st.warning("Unable to check alerts against current market data")
        
        # Display active alerts table
        alerts_data = []
        
        for i, alert in enumerate(active_alerts):
            try:
                # Get current status
                current_data = crypto_api.get_market_data([alert['coin']])
                
                if not current_data.empty:
                    coin_info = current_data.iloc[0]
                    current_price = coin_info['current_price']
                    change_24h = coin_info['price_change_percentage_24h']
                    
                    # Determine how close we are to triggering
                    if alert['type'] == "Price Above":
                        distance = ((alert['threshold'] - current_price) / current_price) * 100
                        status = f"{distance:.1f}% away" if distance > 0 else "TRIGGERED"
                    elif alert['type'] == "Price Below":
                        distance = ((current_price - alert['threshold']) / current_price) * 100
                        status = f"{distance:.1f}% away" if distance > 0 else "TRIGGERED"
                    elif alert['type'] == "% Change Above":
                        distance = alert['threshold'] - change_24h
                        status = f"{distance:.1f}% to go" if distance > 0 else "TRIGGERED"
                    elif alert['type'] == "% Change Below":
                        distance = change_24h - alert['threshold']
                        status = f"{distance:.1f}% to go" if distance > 0 else "TRIGGERED"
                    else:
                        status = "Unknown"
                    
                    current_value = f"${current_price:.4f}" if 'Price' in alert['type'] else f"{change_24h:.2f}%"
                    
                else:
                    status = "Error"
                    current_value = "N/A"
                
            except Exception as e:
                status = "Error"
                current_value = "N/A"
            
            alerts_data.append({
                'ID': i,
                'Coin': alert['coin'].replace('-', ' ').title(),
                'Type': alert['type'],
                'Threshold': f"${alert['threshold']:.4f}" if 'Price' in alert['type'] else f"{alert['threshold']:.2f}%",
                'Current Value': current_value,
                'Status': status,
                'Created': alert['created_at'].strftime('%Y-%m-%d %H:%M'),
                'Action': 'Delete'
            })
        
        # Display alerts table
        alerts_df = pd.DataFrame(alerts_data)
        
        # Style the status column
        def style_status(val):
            if val == "TRIGGERED":
                return 'background-color: #FFB6C1; color: black; font-weight: bold'
            elif "away" in val or "to go" in val:
                return 'background-color: #FFFFE0; color: black'
            elif val == "Error":
                return 'background-color: #F0F0F0; color: red'
            else:
                return ''
        
        styled_alerts = alerts_df.style.applymap(style_status, subset=['Status'])
        
        # Display table without action column first
        display_df = alerts_df.drop('Action', axis=1)
        st.dataframe(styled_alerts, use_container_width=True, hide_index=True)
        
        # Delete buttons
        st.write("**Delete Alerts:**")
        delete_cols = st.columns(min(len(active_alerts), 5))  # Max 5 columns
        
        for i, alert in enumerate(active_alerts):
            col_idx = i % 5
            with delete_cols[col_idx]:
                coin_name = alert['coin'].replace('-', ' ').title()
                if st.button(f"🗑️ Delete {coin_name}", key=f"delete_{i}"):
                    try:
                        alerts.remove_alert(i)
                        st.success(f"Alert for {coin_name} deleted")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to delete alert: {str(e)}")
        
        # Bulk actions
        st.write("**Bulk Actions:**")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔕 Disable All Alerts"):
                alerts.clear_all_alerts()
                st.success("All alerts disabled")
                st.rerun()
        
        with col2:
            if st.button("🔄 Refresh Alert Status"):
                st.rerun()
    
    else:
        st.info("📝 No active alerts. Create one using the form above!")
        
        # Suggested alerts based on current market conditions
        st.subheader("💡 Suggested Alerts")
        
        try:
            market_data = crypto_api.get_market_data(selected_coins)
            
            if not market_data.empty:
                st.write("**Based on current market conditions:**")
                
                for _, coin in market_data.head(3).iterrows():
                    current_price = coin['current_price']
                    change_24h = coin['price_change_percentage_24h']
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write(f"**{coin['name']}**")
                        st.write(f"Current: ${current_price:.4f}")
                        st.write(f"24h: {change_24h:.2f}%")
                    
                    with col2:
                        # Suggest support level (5% below current price)
                        support_level = current_price * 0.95
                        st.write("**Suggested Support Alert:**")
                        st.write(f"Price Below ${support_level:.4f}")
                        if st.button(f"Add Support Alert", key=f"support_{coin['id']}"):
                            alerts.add_alert(coin['id'], "Price Below", support_level)
                            st.success("Support alert added!")
                            st.rerun()
                    
                    with col3:
                        # Suggest resistance level (5% above current price)
                        resistance_level = current_price * 1.05
                        st.write("**Suggested Resistance Alert:**")
                        st.write(f"Price Above ${resistance_level:.4f}")
                        if st.button(f"Add Resistance Alert", key=f"resistance_{coin['id']}"):
                            alerts.add_alert(coin['id'], "Price Above", resistance_level)
                            st.success("Resistance alert added!")
                            st.rerun()
                    
                    st.markdown("---")
        
        except Exception as e:
            st.info("Unable to generate suggested alerts at this time.")
    
    st.markdown("---")
    
    # Triggered alerts history
    st.subheader("🔥 Recently Triggered Alerts")
    
    triggered_alerts = alerts.get_triggered_alerts()
    
    if triggered_alerts:
        # Show last 20 triggered alerts
        recent_triggered = triggered_alerts[-20:]
        
        triggered_data = []
        for alert in recent_triggered:
            triggered_data.append({
                'Coin': alert['coin'].replace('-', ' ').title(),
                'Type': alert['type'],
                'Threshold': f"${alert['threshold']:.4f}" if 'Price' in alert['type'] else f"{alert['threshold']:.2f}%",
                'Triggered Price': f"${alert.get('triggered_price', 0):.4f}" if alert.get('triggered_price') else "N/A",
                'Triggered At': alert.get('triggered_at', 'Unknown'),
                'Status': '🔥 TRIGGERED'
            })
        
        triggered_df = pd.DataFrame(triggered_data)
        
        # Style triggered alerts
        def style_triggered(val):
            if val == '🔥 TRIGGERED':
                return 'background-color: #FF6B6B; color: white; font-weight: bold'
            return ''
        
        styled_triggered = triggered_df.style.applymap(style_triggered, subset=['Status'])
        st.dataframe(styled_triggered, use_container_width=True, hide_index=True)
        
        # Clear triggered alerts button
        if st.button("🧹 Clear Triggered Alerts History"):
            alerts.clear_triggered_alerts()
            st.success("Triggered alerts history cleared")
            st.rerun()
    
    else:
        st.info("📝 No triggered alerts yet. Active alerts will appear here when conditions are met.")
    
    # Alert statistics
    st.markdown("---")
    st.subheader("📊 Alert Statistics")
    
    alert_summary = alerts.get_alert_summary()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Active Alerts", alert_summary['active_alerts'])
    
    with col2:
        st.metric("Triggered Alerts", alert_summary['triggered_alerts'])
    
    with col3:
        st.metric("Total Created", alert_summary['total_alerts_created'])
    
    # Alert types breakdown
    if active_alerts:
        st.write("**Active Alerts by Type:**")
        
        alert_types = {}
        for alert in active_alerts:
            alert_type = alert['type']
            alert_types[alert_type] = alert_types.get(alert_type, 0) + 1
        
        for alert_type, count in alert_types.items():
            st.write(f"• {alert_type}: {count}")
    
    # Usage tips
    with st.expander("💡 Alert Usage Tips"):
        st.markdown("""
        **How to use alerts effectively:**
        
        1. **Support & Resistance**: Set alerts at key technical levels to catch breakouts
        2. **Risk Management**: Use price alerts to protect your portfolio from major moves
        3. **Opportunity Alerts**: Set percentage change alerts to catch momentum moves
        4. **Multiple Timeframes**: Consider both short-term and long-term price targets
        5. **Regular Review**: Periodically review and update your alerts based on market conditions
        
        **Alert Types Explained:**
        - **Price Above**: Triggers when price rises above the set level
        - **Price Below**: Triggers when price falls below the set level  
        - **% Change Above**: Triggers when 24h change exceeds the set percentage
        - **% Change Below**: Triggers when 24h change falls below the set percentage
        
        **Note**: Alerts are checked every time you refresh the page or navigate between sections.
        """)
