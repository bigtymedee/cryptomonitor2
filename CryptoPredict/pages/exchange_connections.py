import streamlit as st
from utils.exchange_integration import ExchangeManager
import json

def create_exchange_card(exchange_name: str, status: str, balances: dict = None, error: str = None) -> str:
    """Create exchange connection status card"""
    if status == "connected":
        color = "#10b981"
        icon = "✅"
        status_text = "Connected"
    elif status == "error":
        color = "#ef4444"
        icon = "❌"
        status_text = "Connection Error"
    else:
        color = "#6b7280"
        icon = "⚪"
        status_text = "Not Connected"
    
    exchange_display = {
        "coinbase": "Coinbase Advanced Trade",
        "crypto_com": "Crypto.com Exchange"
    }
    
    balance_info = ""
    if balances and not error:
        total_assets = len([b for b in balances.values() if b.get("available", 0) > 0])
        balance_info = f"<div style='margin-top: 0.5rem; color: #6b7280; font-size: 0.9rem;'>{total_assets} assets with balance</div>"
    elif error:
        balance_info = f"<div style='margin-top: 0.5rem; color: #ef4444; font-size: 0.9rem;'>Error: {error}</div>"
    
    return f"""
    <div style="
        background: rgba(255, 255, 255, 0.95);
        border-left: 4px solid {color};
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    ">
        <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
            <span style="font-size: 1.2rem; margin-right: 0.5rem;">{icon}</span>
            <h3 style="margin: 0; color: #1f2937; font-weight: 600;">{exchange_display.get(exchange_name, exchange_name)}</h3>
        </div>
        <div style="color: {color}; font-weight: 600; margin-bottom: 0.5rem;">
            {status_text}
        </div>
        {balance_info}
    </div>
    """

def show_exchange_connections() -> None:
    """Display exchange connection management interface"""
    
    # Get current user
    current_user = st.session_state.get('username')
    if not current_user and not st.session_state.get('demo_mode', False):
        st.error("Please sign in to connect exchange accounts")
        return
    
    # Hero section
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(16, 185, 129, 0.15) 100%);
        border-radius: 20px;
        padding: 2rem;
        margin: 2rem 0;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.2);
        backdrop-filter: blur(10px);
    ">
        <h1 style="margin: 0 0 1rem 0; color: #1f2937; font-weight: 700; font-size: 2.5rem;">
            🔗 Exchange Connections
        </h1>
        <p style="margin: 0; color: #6b7280; font-size: 1.2rem;">
            Connect your Coinbase and Crypto.com accounts for live trading
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.get('demo_mode', False):
        st.warning("🚨 Demo Mode: Exchange connections are not available in demo mode. Please create an account to connect real exchanges.")
        return
    
    # Initialize exchange manager
    exchange_manager = ExchangeManager(current_user)
    
    # Connection status overview
    st.markdown("### 📊 Connection Status")
    
    all_balances = exchange_manager.get_all_balances()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Coinbase status
        coinbase_status = "not_connected"
        coinbase_balances = None
        coinbase_error = None
        
        if "coinbase" in exchange_manager.exchanges:
            test_result = exchange_manager.test_exchange_connection("coinbase")
            if test_result["success"]:
                coinbase_status = "connected"
                coinbase_balances = all_balances.get("coinbase", {})
                if "error" in coinbase_balances:
                    coinbase_error = coinbase_balances["error"]
                    coinbase_status = "error"
            else:
                coinbase_status = "error"
                coinbase_error = test_result["message"]
        
        st.markdown(
            create_exchange_card("coinbase", coinbase_status, coinbase_balances, coinbase_error),
            unsafe_allow_html=True
        )
    
    with col2:
        # Crypto.com status
        crypto_com_status = "not_connected"
        crypto_com_balances = None
        crypto_com_error = None
        
        if "crypto_com" in exchange_manager.exchanges:
            test_result = exchange_manager.test_exchange_connection("crypto_com")
            if test_result["success"]:
                crypto_com_status = "connected"
                crypto_com_balances = all_balances.get("crypto_com", {})
                if "error" in crypto_com_balances:
                    crypto_com_error = crypto_com_balances["error"]
                    crypto_com_status = "error"
            else:
                crypto_com_status = "error"
                crypto_com_error = test_result["message"]
        
        st.markdown(
            create_exchange_card("crypto_com", crypto_com_status, crypto_com_balances, crypto_com_error),
            unsafe_allow_html=True
        )
    
    st.markdown("---")
    
    # Add/Manage connections
    st.markdown("### ⚙️ Manage Connections")
    
    tab1, tab2, tab3 = st.tabs(["🔗 Add Connection", "💰 Portfolio Overview", "⚡ Live Trading"])
    
    with tab1:
        show_add_connection_interface(exchange_manager)
    
    with tab2:
        show_portfolio_overview(exchange_manager, all_balances)
    
    with tab3:
        show_live_trading_interface(exchange_manager)

def show_add_connection_interface(exchange_manager) -> None:
    """Show interface to add new exchange connections"""
    st.markdown("#### Connect Your Exchange Account")
    
    exchange_choice = st.selectbox(
        "Choose Exchange:",
        ["coinbase", "crypto_com"],
        format_func=lambda x: "Coinbase Advanced Trade" if x == "coinbase" else "Crypto.com Exchange"
    )
    
    if exchange_choice == "coinbase":
        show_coinbase_setup_form(exchange_manager)
    elif exchange_choice == "crypto_com":
        show_crypto_com_setup_form(exchange_manager)

def show_coinbase_setup_form(exchange_manager) -> None:
    """Show Coinbase API setup form"""
    st.markdown("##### 🔵 Coinbase Advanced Trade Setup")
    
    with st.expander("📋 How to get Coinbase API credentials", expanded=False):
        st.markdown("""
        **Step 1:** Log into your Coinbase account
        1. Go to [Coinbase Advanced Trade](https://advanced.coinbase.com/)
        2. Click on your profile icon (top right)
        3. Select "API" from the dropdown menu
        
        **Step 2:** Create API Key
        1. Click "New API Key"
        2. Give it a name like "Crypto Monitor"
        3. Select permissions: "View" and "Trade"
        4. Add your IP address if prompted
        5. Save the API Key and Secret securely
        
        **Step 3:** Enter credentials below
        """)
    
    with st.form("coinbase_credentials"):
        api_key = st.text_input(
            "API Key:",
            type="password",
            help="Your Coinbase Advanced Trade API Key"
        )
        
        api_secret = st.text_input(
            "API Secret:",
            type="password", 
            help="Your Coinbase Advanced Trade API Secret"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            test_button = st.form_submit_button("🔍 Test Connection", type="secondary")
        
        with col2:
            save_button = st.form_submit_button("💾 Save & Connect", type="primary")
        
        if test_button and api_key and api_secret:
            # Test connection without saving
            from utils.exchange_integration import CoinbaseAdvancedIntegration
            test_exchange = CoinbaseAdvancedIntegration(api_key, api_secret)
            result = test_exchange.test_connection()
            
            if result["success"]:
                st.success("✅ Connection test successful!")
            else:
                st.error(f"❌ Connection failed: {result['message']}")
        
        if save_button and api_key and api_secret:
            if exchange_manager.save_exchange_credentials("coinbase", api_key, api_secret):
                test_result = exchange_manager.test_exchange_connection("coinbase")
                if test_result["success"]:
                    st.success("✅ Coinbase connected successfully!")
                    st.rerun()
                else:
                    st.error(f"❌ Connection failed: {test_result['message']}")
            else:
                st.error("Failed to save credentials")

def show_crypto_com_setup_form(exchange_manager) -> None:
    """Show Crypto.com API setup form"""
    st.markdown("##### 🔷 Crypto.com Exchange Setup")
    
    with st.expander("📋 How to get Crypto.com API credentials", expanded=False):
        st.markdown("""
        **Step 1:** Log into Crypto.com Exchange
        1. Go to [Crypto.com Exchange](https://crypto.com/exchange/)
        2. Sign in to your account
        3. Go to "API Management" in account settings
        
        **Step 2:** Create API Key
        1. Click "Create API Key"
        2. Give it a name like "Crypto Monitor"
        3. Select permissions: "Read" and "Trade"
        4. Set IP restrictions if needed
        5. Complete 2FA verification
        6. Save the API Key and Secret
        
        **Step 3:** Enter credentials below
        """)
    
    with st.form("crypto_com_credentials"):
        api_key = st.text_input(
            "API Key:",
            type="password",
            help="Your Crypto.com Exchange API Key"
        )
        
        api_secret = st.text_input(
            "API Secret:",
            type="password",
            help="Your Crypto.com Exchange API Secret"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            test_button = st.form_submit_button("🔍 Test Connection", type="secondary")
        
        with col2:
            save_button = st.form_submit_button("💾 Save & Connect", type="primary")
        
        if test_button and api_key and api_secret:
            # Test connection without saving
            from utils.exchange_integration import CryptoComIntegration
            test_exchange = CryptoComIntegration(api_key, api_secret)
            result = test_exchange.test_connection()
            
            if result["success"]:
                st.success("✅ Connection test successful!")
            else:
                st.error(f"❌ Connection failed: {result['message']}")
        
        if save_button and api_key and api_secret:
            if exchange_manager.save_exchange_credentials("crypto_com", api_key, api_secret):
                test_result = exchange_manager.test_exchange_connection("crypto_com")
                if test_result["success"]:
                    st.success("✅ Crypto.com connected successfully!")
                    st.rerun()
                else:
                    st.error(f"❌ Connection failed: {test_result['message']}")
            else:
                st.error("Failed to save credentials")

def show_portfolio_overview(exchange_manager, all_balances) -> None:
    """Show portfolio overview from connected exchanges"""
    st.markdown("#### 💰 Live Portfolio Overview")
    
    if not exchange_manager.exchanges:
        st.info("💡 Connect an exchange account to view your live portfolio")
        return
    
    total_portfolio_value = 0
    
    for exchange_name, balances in all_balances.items():
        if "error" in balances:
            st.error(f"❌ {exchange_name}: {balances['error']}")
            continue
        
        if not balances:
            st.info(f"ℹ️ {exchange_name}: No balances found")
            continue
        
        st.markdown(f"##### 📊 {exchange_name.replace('_', '.').title()}")
        
        # Create balance display
        balance_data = []
        for currency, balance_info in balances.items():
            if balance_info["available"] > 0:
                balance_data.append({
                    "Currency": currency,
                    "Available": f"{balance_info['available']:.6f}",
                    "Value (USD)": "Calculating..." # Would need price data
                })
        
        if balance_data:
            st.dataframe(balance_data, use_container_width=True, hide_index=True)
        else:
            st.info(f"No active balances in {exchange_name}")
        
        st.markdown("---")

def show_live_trading_interface(exchange_manager) -> None:
    """Show live trading interface"""
    st.markdown("#### ⚡ Live Trading")
    
    if not exchange_manager.exchanges:
        st.warning("⚠️ Connect an exchange account to enable live trading")
        return
    
    st.markdown("##### 🔄 Place Market Order")
    
    with st.form("live_trade_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            exchange_choice = st.selectbox(
                "Exchange:",
                list(exchange_manager.exchanges.keys()),
                format_func=lambda x: x.replace('_', '.').title()
            )
            
            trade_type = st.selectbox("Order Type:", ["BUY", "SELL"])
            
            symbol = st.text_input("Symbol:", placeholder="BTC, ETH, ADA", help="Cryptocurrency symbol").upper()
        
        with col2:
            if trade_type == "BUY":
                amount = st.number_input(
                    "USD Amount:", 
                    min_value=1.0, 
                    step=1.0,
                    help="Amount in USD to spend"
                )
            else:
                amount = st.number_input(
                    "Quantity:", 
                    min_value=0.000001, 
                    step=0.000001,
                    format="%.6f",
                    help="Amount of crypto to sell"
                )
            
            st.markdown("**⚠️ Warning**")
            st.error("This will place a REAL order on your exchange account!")
        
        # Trading confirmation
        confirm_trade = st.checkbox("I understand this is a real trade with real money")
        
        execute_button = st.form_submit_button(
            f"🚀 Execute {trade_type} Order", 
            type="primary",
            disabled=not confirm_trade
        )
        
        if execute_button and symbol and amount > 0:
            if not confirm_trade:
                st.error("Please confirm you understand this is a real trade")
                return
            
            # Execute trade
            with st.spinner(f"Executing {trade_type} order..."):
                result = exchange_manager.place_order_on_exchange(
                    exchange_choice, symbol, trade_type, amount
                )
            
            if result["success"]:
                st.success(f"✅ {result['message']}")
                if "order_id" in result:
                    st.info(f"Order ID: {result['order_id']}")
            else:
                st.error(f"❌ Trade failed: {result['error']}")
    
    # Disconnect exchange option
    st.markdown("---")
    st.markdown("##### 🔌 Manage Connections")
    
    if exchange_manager.exchanges:
        disconnect_exchange = st.selectbox(
            "Disconnect Exchange:",
            [""] + list(exchange_manager.exchanges.keys()),
            format_func=lambda x: "Select exchange..." if x == "" else x.replace('_', '.').title()
        )
        
        if disconnect_exchange and st.button(f"🗑️ Disconnect {disconnect_exchange.title()}", type="secondary"):
            if exchange_manager.remove_exchange(disconnect_exchange):
                st.success(f"✅ Disconnected from {disconnect_exchange}")
                st.rerun()
            else:
                st.error("Failed to disconnect exchange")