import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

def _display_positions(positions, crypto_api, portfolio, portfolio_type):
    """Helper function to display positions for a specific portfolio type"""
    if not positions:
        return
    
    positions_data = []
    
    for position in positions:
        try:
            # Get current price
            current_price = crypto_api.get_current_price(position['symbol'].lower())
            
            if current_price:
                current_value = position['quantity'] * current_price
                total_cost = position['quantity'] * position['avg_price']
                pnl = current_value - total_cost
                pnl_percentage = (pnl / total_cost) * 100 if total_cost > 0 else 0
                
                positions_data.append({
                    'Symbol': position['symbol'].upper(),
                    'Quantity': f"{position['quantity']:.6f}",
                    'Avg Price': f"${position['avg_price']:.2f}",
                    'Current Price': f"${current_price:.2f}",
                    'Value': f"${current_value:.2f}",
                    'P&L': f"${pnl:.2f}",
                    'P&L %': f"{pnl_percentage:.2f}%"
                })
            else:
                # Fallback if price unavailable
                current_value = position['quantity'] * position['avg_price']
                positions_data.append({
                    'Symbol': position['symbol'].upper(),
                    'Quantity': f"{position['quantity']:.6f}",
                    'Avg Price': f"${position['avg_price']:.2f}",
                    'Current Price': "N/A",
                    'Value': f"${current_value:.2f}",
                    'P&L': "N/A",
                    'P&L %': "N/A"
                })
        except Exception as e:
            st.error(f"Error fetching data for {position['symbol']}: {str(e)}")
    
    if positions_data:
        # Create DataFrame
        positions_df = pd.DataFrame(positions_data)
        
        # Style the dataframe
        def color_pnl(val):
            if val == "N/A":
                return ''
            try:
                if '%' in val:
                    num_val = float(val.replace('%', ''))
                else:
                    num_val = float(val.replace('$', '').replace(',', ''))
                return 'color: green' if num_val >= 0 else 'color: red'
            except:
                return ''
        
        styled_df = positions_df.style.map(color_pnl, subset=['P&L', 'P&L %'])
        st.dataframe(styled_df, use_container_width=True)
        
        # Position actions
        st.write("**Position Actions**")
        
        selected_symbol = st.selectbox(
            "Select position for actions:",
            [pos['Symbol'] for pos in positions_data],
            key=f"select_{portfolio_type}"
        )
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("Sell 25%", key=f"sell25_{portfolio_type}_{selected_symbol}"):
                try:
                    target_positions = portfolio.manual_positions if portfolio_type == 'manual' else portfolio.ai_positions
                    if selected_symbol in target_positions:
                        position = target_positions[selected_symbol]
                        quantity_to_sell = position['quantity'] * 0.25
                        current_price = crypto_api.get_current_price(selected_symbol.lower())
                        if current_price:
                            portfolio.sell(selected_symbol, quantity_to_sell, current_price, portfolio_type)
                            st.success(f"Sold 25% of {selected_symbol}")
                            st.rerun()
                        else:
                            st.error("Unable to get current price")
                except Exception as e:
                    st.error(f"Error selling position: {str(e)}")
        
        with col2:
            if st.button("Sell 50%", key=f"sell50_{portfolio_type}_{selected_symbol}"):
                try:
                    target_positions = portfolio.manual_positions if portfolio_type == 'manual' else portfolio.ai_positions
                    if selected_symbol in target_positions:
                        position = target_positions[selected_symbol]
                        quantity_to_sell = position['quantity'] * 0.50
                        current_price = crypto_api.get_current_price(selected_symbol.lower())
                        if current_price:
                            portfolio.sell(selected_symbol, quantity_to_sell, current_price, portfolio_type)
                            st.success(f"Sold 50% of {selected_symbol}")
                            st.rerun()
                        else:
                            st.error("Unable to get current price")
                except Exception as e:
                    st.error(f"Error selling position: {str(e)}")
        
        with col3:
            if st.button("Sell 75%", key=f"sell75_{portfolio_type}_{selected_symbol}"):
                try:
                    target_positions = portfolio.manual_positions if portfolio_type == 'manual' else portfolio.ai_positions
                    if selected_symbol in target_positions:
                        position = target_positions[selected_symbol]
                        quantity_to_sell = position['quantity'] * 0.75
                        current_price = crypto_api.get_current_price(selected_symbol.lower())
                        if current_price:
                            portfolio.sell(selected_symbol, quantity_to_sell, current_price, portfolio_type)
                            st.success(f"Sold 75% of {selected_symbol}")
                            st.rerun()
                        else:
                            st.error("Unable to get current price")
                except Exception as e:
                    st.error(f"Error selling position: {str(e)}")
        
        with col4:
            if st.button("Sell All", key=f"sellall_{portfolio_type}_{selected_symbol}"):
                try:
                    target_positions = portfolio.manual_positions if portfolio_type == 'manual' else portfolio.ai_positions
                    if selected_symbol in target_positions:
                        position = target_positions[selected_symbol]
                        current_price = crypto_api.get_current_price(selected_symbol.lower())
                        if current_price:
                            portfolio.sell(selected_symbol, position['quantity'], current_price, portfolio_type)
                            st.success(f"Sold all {selected_symbol}")
                            st.rerun()
                        else:
                            st.error("Unable to get current price")
                except Exception as e:
                    st.error(f"Error selling position: {str(e)}")

def show_portfolio(crypto_api, portfolio):
    """Display portfolio management interface with dual portfolio support"""
    
    st.header("💼 Portfolio Management")
    
    # Get portfolio data for both sections
    manual_positions = portfolio.get_manual_positions()
    ai_positions = portfolio.get_ai_positions()
    portfolio_summary = portfolio.get_portfolio_summary()
    
    # Portfolio overview
    st.subheader("📊 Portfolio Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        cash_balance = portfolio_summary['cash_balance']
        st.metric("Cash Balance", f"${cash_balance:,.2f}")
    
    with col2:
        total_positions = len(manual_positions) + len(ai_positions)
        st.metric("Active Positions", total_positions)
    
    with col3:
        total_trades = portfolio_summary['total_trades']
        st.metric("Total Trades", total_trades)
    
    with col4:
        # Calculate portfolio value with current prices
        try:
            current_prices = {}
            total_portfolio_value = cash_balance
            all_positions = manual_positions + ai_positions
            
            for position in all_positions:
                try:
                    current_price = crypto_api.get_current_price(position['symbol'].lower())
                    if current_price:
                        current_prices[position['symbol'].lower()] = current_price
                        total_portfolio_value += position['quantity'] * current_price
                    else:
                        # Fallback to average price
                        total_portfolio_value += position['quantity'] * position['avg_price']
                except:
                    total_portfolio_value += position['quantity'] * position['avg_price']
            
            st.metric("Total Value", f"${total_portfolio_value:,.2f}")
            
        except Exception as e:
            st.metric("Total Value", "Error")
    
    st.markdown("---")
    
    # Trading interface
    st.subheader("🔄 Execute Trade")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Trade Order**")
        
        trade_type = st.selectbox("Order Type:", ["Buy", "Sell"])
        
        # Symbol input with suggestions
        symbol_input = st.text_input(
            "Symbol:", 
            placeholder="e.g., BTC, ETH, ADA",
            help="Enter cryptocurrency symbol"
        ).upper()
        
        # Portfolio type selection for buys
        if trade_type == "Buy":
            portfolio_type = st.selectbox(
                "Add to Portfolio:", 
                ["manual", "ai"],
                format_func=lambda x: "📊 My Manual Picks (I chose this)" if x == "manual" else "🤖 AI Recommendations (AI chose this)"
            )
        else:
            portfolio_type = "manual"  # Default for sells, will be determined by position location
        
        # Quantity and price inputs
        quantity = st.number_input("Quantity:", min_value=0.000001, step=0.000001, format="%.6f")
        price = st.number_input("Price per unit ($):", min_value=0.0001, step=0.0001, format="%.4f")
    
    with col2:
        st.write("**Order Summary**")
        
        if symbol_input and quantity > 0 and price > 0:
            total_value = quantity * price
            
            st.write(f"**Symbol:** {symbol_input}")
            st.write(f"**Type:** {trade_type}")
            st.write(f"**Quantity:** {quantity:.6f}")
            st.write(f"**Price:** ${price:.4f}")
            st.write(f"**Total Value:** ${total_value:.2f}")
            
            if trade_type == "Buy":
                st.write(f"**Portfolio:** {'My Manual Picks' if portfolio_type == 'manual' else 'AI Recommendations'}")
                if total_value <= cash_balance:
                    st.success("✅ Sufficient funds available")
                else:
                    st.error(f"❌ Insufficient funds. Need ${total_value - cash_balance:.2f} more")
            
            # Execute trade button
            if st.button(f"Execute {trade_type} Order", type="primary"):
                try:
                    if trade_type == "Buy":
                        if total_value <= cash_balance:
                            portfolio.buy(symbol_input, quantity, price, portfolio_type)
                            st.success(f"✅ Successfully bought {quantity:.6f} {symbol_input} at ${price:.4f}")
                            st.rerun()
                        else:
                            st.error("Insufficient funds for this trade")
                    else:  # Sell
                        # Try to sell from manual portfolio first, then AI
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
            st.info("Fill in all trade details to see order summary")
    
    st.markdown("---")
    
    # Create tabs for different portfolio sections
    tab1, tab2 = st.tabs(["📊 My Manual Picks", "🤖 AI Recommendations"])
    
    with tab1:
        st.subheader("📊 My Manual Picks")
        st.write("*Investments you personally selected and purchased*")
        
        # Manual portfolio add/remove interface
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Add to Watchlist**")
            new_coin = st.text_input("Coin Symbol:", placeholder="e.g., BTC, ETH", key="manual_add")
            if st.button("Add to Watchlist", key="add_manual"):
                if new_coin:
                    portfolio.add_to_watchlist(new_coin.upper())
                    st.success(f"Added {new_coin.upper()} to watchlist")
                    st.rerun()
        
        with col2:
            st.write("**Current Watchlist**")
            watchlist = portfolio.get_watchlist()
            if watchlist:
                for coin in watchlist:
                    col_coin, col_remove = st.columns([3, 1])
                    with col_coin:
                        st.write(f"• {coin}")
                    with col_remove:
                        if st.button("❌", key=f"remove_{coin}"):
                            portfolio.remove_from_watchlist(coin)
                            st.rerun()
            else:
                st.info("No coins in watchlist")
        
        # Display manual positions
        if manual_positions:
            _display_positions(manual_positions, crypto_api, portfolio, "manual")
        else:
            st.info("No manual positions. Use the trading interface above to buy coins.")
    
    with tab2:
        st.subheader("🤖 AI-Recommended Portfolio")
        st.write("Best investment opportunities identified by our AI system")
        
        # Display AI positions
        if ai_positions:
            _display_positions(ai_positions, crypto_api, portfolio, "ai")
        else:
            st.info("No AI recommendations yet. Use the Auto-Investor to get AI-recommended investments.")
    
    st.markdown("---")
    
    # Trade history section
    st.subheader("📋 Trade History")
    
    trade_history = portfolio.get_trade_history()
    if not trade_history.empty:
        # Display last 10 trades
        recent_trades = trade_history.head(10)
        
        # Format the display
        display_trades = recent_trades.copy()
        display_trades['timestamp'] = display_trades['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
        display_trades['total'] = display_trades['total'].apply(lambda x: f"${x:.2f}")
        display_trades['price'] = display_trades['price'].apply(lambda x: f"${x:.4f}")
        display_trades['quantity'] = display_trades['quantity'].apply(lambda x: f"{x:.6f}")
        
        # Rename columns for better display
        display_trades = display_trades.rename(columns={
            'timestamp': 'Time',
            'symbol': 'Symbol',
            'type': 'Type',
            'quantity': 'Quantity',
            'price': 'Price',
            'total': 'Total',
            'portfolio_type': 'Portfolio'
        })
        
        st.dataframe(display_trades, use_container_width=True, hide_index=True)
    else:
        st.info("No trade history available. Execute some trades to see history.")