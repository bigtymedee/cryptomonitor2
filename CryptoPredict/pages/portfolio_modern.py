import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

def create_portfolio_card(title, value, subtitle="", icon="💼", color=(59, 130, 246)):
    """Create a modern portfolio metric card"""
    r, g, b = color
    return f"""
    <div style="
        background: linear-gradient(135deg, rgba({r}, {g}, {b}, 0.1) 0%, rgba({r}, {g}, {b}, 0.05) 100%);
        border: 2px solid rgba({r}, {g}, {b}, 0.2);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    ">
        <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
            <span style="font-size: 1.5rem; margin-right: 0.5rem;">{icon}</span>
            <h4 style="margin: 0; color: #374151; font-weight: 600;">{title}</h4>
        </div>
        <div style="font-size: 1.8rem; font-weight: 700; color: #1f2937; margin: 0.5rem 0;">
            {value}
        </div>
        <div style="color: #6b7280; font-size: 0.9rem;">
            {subtitle}
        </div>
    </div>
    """

def create_position_card(position, portfolio_type, crypto_api):
    """Create a modern position card"""
    try:
        # Get current price
        current_price = crypto_api.get_current_price(position['symbol'].lower())
        
        if current_price:
            current_value = position['quantity'] * current_price
            total_cost = position['quantity'] * position['avg_price']
            pnl = current_value - total_cost
            pnl_percentage = (pnl / total_cost) * 100 if total_cost > 0 else 0
        else:
            current_price = position['avg_price']
            current_value = position['quantity'] * current_price
            pnl = 0
            pnl_percentage = 0
        
        # Determine colors
        pnl_color = "#10b981" if pnl >= 0 else "#ef4444"
        portfolio_color = "#3b82f6" if portfolio_type == "manual" else "#8b5cf6"
        portfolio_badge = "📊 My Pick" if portfolio_type == "manual" else "🤖 AI Pick"
        
        return f"""
        <div style="
            background: rgba(255, 255, 255, 0.95);
            border-radius: 16px;
            padding: 1.5rem;
            margin: 1rem 0;
            box-shadow: 0 8px 25px rgba(0,0,0,0.1);
            border-left: 4px solid {portfolio_color};
            transition: transform 0.3s ease;
        ">
            <div style="display: flex; justify-content: between; align-items: center; margin-bottom: 1rem;">
                <div>
                    <h3 style="margin: 0; color: #1f2937; font-weight: 700;">{position['symbol'].upper()}</h3>
                    <span style="background: {portfolio_color}20; color: {portfolio_color}; padding: 0.25rem 0.5rem; border-radius: 12px; font-size: 0.8rem; font-weight: 600;">
                        {portfolio_badge}
                    </span>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 1.2rem; font-weight: 600; color: #1f2937;">
                        ${current_value:.2f}
                    </div>
                    <div style="color: {pnl_color}; font-weight: 600;">
                        {pnl:+.2f} ({pnl_percentage:+.2f}%)
                    </div>
                </div>
            </div>
            
            <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; font-size: 0.9rem;">
                <div>
                    <div style="color: #6b7280; margin-bottom: 0.25rem;">Quantity</div>
                    <div style="font-weight: 600; color: #1f2937;">{position['quantity']:.6f}</div>
                </div>
                <div>
                    <div style="color: #6b7280; margin-bottom: 0.25rem;">Avg Price</div>
                    <div style="font-weight: 600; color: #1f2937;">${position['avg_price']:.4f}</div>
                </div>
                <div>
                    <div style="color: #6b7280; margin-bottom: 0.25rem;">Current Price</div>
                    <div style="font-weight: 600; color: #1f2937;">${current_price:.4f}</div>
                </div>
            </div>
        </div>
        """
    except Exception as e:
        return f"""
        <div style="background: #fee2e2; border: 1px solid #fecaca; border-radius: 8px; padding: 1rem; margin: 1rem 0;">
            <p style="color: #dc2626; margin: 0;">Error loading position data for {position.get('symbol', 'Unknown')}: {str(e)}</p>
        </div>
        """

def show_modern_portfolio(crypto_api, portfolio):
    """Display modern portfolio interface"""
    
    # Hero section
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(59, 130, 246, 0.1) 100%);
        border-radius: 20px;
        padding: 2rem;
        margin: 2rem 0;
        border: 1px solid rgba(255,255,255,0.2);
        backdrop-filter: blur(10px);
    ">
        <h2 style="margin: 0 0 1rem 0; color: #1f2937; font-weight: 700;">
            💼 Portfolio Management
        </h2>
        <p style="margin: 0; color: #6b7280; font-size: 1.1rem;">
            Track your investments across manual picks and AI recommendations
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get portfolio data
    manual_positions = portfolio.get_manual_positions()
    ai_positions = portfolio.get_ai_positions()
    portfolio_summary = portfolio.get_portfolio_summary()
    
    # Portfolio overview metrics
    st.markdown("### 📊 Portfolio Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(
            create_portfolio_card(
                "Cash Balance", 
                f"${portfolio_summary['cash_balance']:,.2f}",
                "Available for investment",
                "💰",
                (16, 185, 129)
            ),
            unsafe_allow_html=True
        )
    
    with col2:
        total_positions = len(manual_positions) + len(ai_positions)
        st.markdown(
            create_portfolio_card(
                "Total Positions", 
                str(total_positions),
                f"My Picks: {len(manual_positions)} | AI Picks: {len(ai_positions)}",
                "📈"
            ),
            unsafe_allow_html=True
        )
    
    with col3:
        st.markdown(
            create_portfolio_card(
                "Total Trades", 
                str(portfolio_summary['total_trades']),
                "Lifetime transactions",
                "🔄",
                (245, 158, 11)
            ),
            unsafe_allow_html=True
        )
    
    with col4:
        # Calculate portfolio value
        total_value = portfolio_summary['cash_balance']
        for position in manual_positions + ai_positions:
            try:
                current_price = crypto_api.get_current_price(position['symbol'].lower())
                if current_price:
                    total_value += position['quantity'] * current_price
                else:
                    total_value += position['quantity'] * position['avg_price']
            except:
                total_value += position['quantity'] * position['avg_price']
        
        st.markdown(
            create_portfolio_card(
                "Total Value", 
                f"${total_value:,.2f}",
                "Cash + positions",
                "💎",
                (139, 92, 246)
            ),
            unsafe_allow_html=True
        )
    
    st.markdown("---")
    
    # Modern trading interface
    st.markdown("### 🔄 Execute Trade")
    
    with st.container():
        st.markdown("""
        <div style="
            background: rgba(255, 255, 255, 0.95);
            border-radius: 16px;
            padding: 2rem;
            margin: 1rem 0;
            box-shadow: 0 8px 25px rgba(0,0,0,0.1);
            border: 1px solid rgba(255,255,255,0.2);
        ">
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📝 Order Details")
            
            trade_type = st.selectbox(
                "Order Type:", 
                ["Buy", "Sell"],
                help="Select buy to add positions, sell to reduce positions"
            )
            
            symbol_input = st.text_input(
                "Symbol:", 
                placeholder="e.g., BTC, ETH, ADA",
                help="Enter cryptocurrency symbol"
            ).upper()
            
            if trade_type == "Buy":
                portfolio_type = st.selectbox(
                    "Add to Portfolio:", 
                    ["manual", "ai"],
                    format_func=lambda x: "📊 My Manual Picks (I chose this)" if x == "manual" else "🤖 AI Recommendations (AI chose this)",
                    help="Choose which portfolio section to add this investment to"
                )
            else:
                portfolio_type = "manual"  # Will be determined automatically
            
            quantity = st.number_input(
                "Quantity:", 
                min_value=0.000001, 
                step=0.000001, 
                format="%.6f",
                help="Amount of cryptocurrency to trade"
            )
            
            price = st.number_input(
                "Price per unit ($):", 
                min_value=0.0001, 
                step=0.0001, 
                format="%.4f",
                help="Price per unit in USD"
            )
        
        with col2:
            st.markdown("#### 📋 Order Summary")
            
            if symbol_input and quantity > 0 and price > 0:
                total_value = quantity * price
                
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(16, 185, 129, 0.1) 100%);
                    border-radius: 12px;
                    padding: 1.5rem;
                    margin: 1rem 0;
                ">
                    <div style="margin-bottom: 1rem;">
                        <strong style="color: #1f2937;">Order Details:</strong>
                    </div>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; font-size: 0.9rem;">
                        <div>Symbol:</div><div><strong>{symbol_input}</strong></div>
                        <div>Type:</div><div><strong>{trade_type}</strong></div>
                        <div>Quantity:</div><div><strong>{quantity:.6f}</strong></div>
                        <div>Price:</div><div><strong>${price:.4f}</strong></div>
                        <div>Total:</div><div><strong>${total_value:.2f}</strong></div>
                        {"<div>Portfolio:</div><div><strong>" + ("My Manual Picks" if portfolio_type == "manual" else "AI Recommendations") + "</strong></div>" if trade_type == "Buy" else ""}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Fund check for buys
                if trade_type == "Buy":
                    if total_value <= portfolio_summary['cash_balance']:
                        st.success("✅ Sufficient funds available")
                    else:
                        st.error(f"❌ Insufficient funds. Need ${total_value - portfolio_summary['cash_balance']:.2f} more")
                
                # Execute button
                if st.button(f"🚀 Execute {trade_type} Order", type="primary", use_container_width=True):
                    try:
                        if trade_type == "Buy":
                            if total_value <= portfolio_summary['cash_balance']:
                                portfolio.buy(symbol_input, quantity, price, portfolio_type)
                                st.success(f"✅ Successfully bought {quantity:.6f} {symbol_input} at ${price:.4f}")
                                st.rerun()
                            else:
                                st.error("Insufficient funds for this trade")
                        else:  # Sell
                            # Try manual first, then AI
                            try:
                                portfolio.sell(symbol_input, quantity, price, "manual")
                                st.success(f"✅ Successfully sold {quantity:.6f} {symbol_input} at ${price:.4f}")
                                st.rerun()
                            except:
                                portfolio.sell(symbol_input, quantity, price, "ai")
                                st.success(f"✅ Successfully sold {quantity:.6f} {symbol_input} at ${price:.4f}")
                                st.rerun()
                    
                    except Exception as e:
                        st.error(f"Trade failed: {str(e)}")
            else:
                st.info("💡 Fill in all trade details to see order summary")
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Portfolio sections with clear naming
    tab1, tab2 = st.tabs(["📊 My Manual Picks", "🤖 AI Recommendations"])
    
    with tab1:
        st.markdown("### 📊 My Manual Picks")
        st.markdown("*Investments you personally selected and purchased*")
        
        # Watchlist management
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### ➕ Add to Watchlist")
            new_coin = st.text_input("Coin Symbol:", placeholder="e.g., BTC, ETH", key="manual_watchlist")
            if st.button("Add to Watchlist", key="add_manual_coin", use_container_width=True):
                if new_coin:
                    portfolio.add_to_watchlist(new_coin.upper())
                    st.success(f"Added {new_coin.upper()} to watchlist")
                    st.rerun()
        
        with col2:
            st.markdown("#### 👁️ Current Watchlist")
            watchlist = portfolio.get_watchlist()
            if watchlist:
                for coin in watchlist:
                    col_coin, col_remove = st.columns([4, 1])
                    with col_coin:
                        st.markdown(f"• **{coin}**")
                    with col_remove:
                        if st.button("🗑️", key=f"remove_watchlist_{coin}", help=f"Remove {coin}"):
                            portfolio.remove_from_watchlist(coin)
                            st.rerun()
            else:
                st.info("No coins in watchlist")
        
        # Manual positions
        if manual_positions:
            st.markdown("#### 💼 Manual Positions")
            for position in manual_positions:
                st.markdown(
                    create_position_card(position, "manual", crypto_api),
                    unsafe_allow_html=True
                )
        else:
            st.info("📝 No manual positions. Use the trading interface above to buy coins.")
    
    with tab2:
        st.markdown("### 🤖 AI-Recommended Portfolio")
        st.markdown("Best investment opportunities identified by our AI system")
        
        if ai_positions:
            st.markdown("#### 🎯 AI Positions")
            for position in ai_positions:
                st.markdown(
                    create_position_card(position, "ai", crypto_api),
                    unsafe_allow_html=True
                )
        else:
            st.info("🤖 No AI recommendations yet. Use the Auto-Investor to get AI-recommended investments.")
    
    st.markdown("---")
    
    # Trade history with modern styling
    st.markdown("### 📋 Trade History")
    
    trade_history = portfolio.get_trade_history()
    if not trade_history.empty:
        # Modern trade history table
        recent_trades = trade_history.head(10)
        
        # Create a styled dataframe
        display_trades = recent_trades.copy()
        display_trades['timestamp'] = display_trades['timestamp'].dt.strftime('%Y-%m-%d %H:%M')
        display_trades['total'] = display_trades['total'].apply(lambda x: f"${x:.2f}")
        display_trades['price'] = display_trades['price'].apply(lambda x: f"${x:.4f}")
        display_trades['quantity'] = display_trades['quantity'].apply(lambda x: f"{x:.6f}")
        
        # Rename columns
        display_trades = display_trades.rename(columns={
            'timestamp': 'Time',
            'symbol': 'Symbol',
            'type': 'Type',
            'quantity': 'Quantity',
            'price': 'Price',
            'total': 'Total',
            'portfolio_type': 'Portfolio'
        })
        
        # Add portfolio type formatting
        display_trades['Portfolio'] = display_trades['Portfolio'].apply(
            lambda x: f"📊 My Pick" if x == "manual" else f"🤖 AI Pick"
        )
        
        st.dataframe(
            display_trades, 
            use_container_width=True, 
            hide_index=True
        )
    else:
        st.info("📝 No trade history available. Execute some trades to see history.")