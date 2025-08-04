import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

def show_technical_analysis(crypto_api, ta, selected_coins):
    """Display detailed technical analysis for selected cryptocurrencies"""
    
    st.header("🔍 Technical Analysis")
    
    # Coin selection
    if not selected_coins:
        st.warning("Please select at least one cryptocurrency from the sidebar.")
        return
    
    selected_coin = st.selectbox(
        "Select cryptocurrency for detailed analysis:",
        selected_coins,
        format_func=lambda x: x.replace('-', ' ').title()
    )
    
    # Time period selection
    col1, col2 = st.columns(2)
    with col1:
        time_period = st.selectbox(
            "Analysis Period:",
            ["7 days", "30 days", "90 days", "180 days", "365 days"],
            index=1
        )
    
    with col2:
        show_volume = st.checkbox("Show Volume", value=True)
    
    # Convert time period to days
    period_map = {
        "7 days": 7,
        "30 days": 30,
        "90 days": 90,
        "180 days": 180,
        "365 days": 365
    }
    days = period_map[time_period]
    
    try:
        # Get historical data
        with st.spinner(f"Loading {time_period} of data for {selected_coin}..."):
            historical_data = crypto_api.get_historical_data(selected_coin, days=days)
        
        if historical_data.empty:
            st.error(f"Unable to fetch historical data for {selected_coin}. Please try again.")
            return
        
        # Calculate technical indicators
        with st.spinner("Calculating technical indicators..."):
            indicators = ta.calculate_indicators(historical_data)
            signals = ta.generate_signals(historical_data)
        
        if indicators.empty:
            st.error("Unable to calculate technical indicators.")
            return
        
        # Get current market data for the coin
        current_data = crypto_api.get_market_data([selected_coin])
        coin_info = current_data.iloc[0] if not current_data.empty else None
        
        # Display current price and key metrics
        if coin_info is not None:
            st.subheader(f"📊 {coin_info['name']} ({coin_info['symbol'].upper()})")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                current_price = coin_info['current_price']
                st.metric("Current Price", f"${current_price:,.4f}")
            
            with col2:
                change_24h = coin_info['price_change_percentage_24h']
                st.metric("24h Change", f"{change_24h:.2f}%", delta=f"{change_24h:.2f}%")
            
            with col3:
                market_cap = coin_info['market_cap']
                if market_cap > 1e9:
                    market_cap_str = f"${market_cap/1e9:.1f}B"
                else:
                    market_cap_str = f"${market_cap/1e6:.1f}M"
                st.metric("Market Cap", market_cap_str)
            
            with col4:
                volume_24h = coin_info['total_volume']
                if volume_24h > 1e9:
                    volume_str = f"${volume_24h/1e9:.1f}B"
                else:
                    volume_str = f"${volume_24h/1e6:.1f}M"
                st.metric("24h Volume", volume_str)
        
        st.markdown("---")
        
        # Technical indicators summary
        st.subheader("📈 Technical Indicators")
        
        if not indicators.empty:
            latest_indicators = indicators.iloc[-1]
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.write("**Moving Averages**")
                if 'sma_20' in latest_indicators:
                    st.write(f"SMA (20): ${latest_indicators['sma_20']:.4f}")
                if 'ema_12' in latest_indicators:
                    st.write(f"EMA (12): ${latest_indicators['ema_12']:.4f}")
                if 'ema_26' in latest_indicators:
                    st.write(f"EMA (26): ${latest_indicators['ema_26']:.4f}")
            
            with col2:
                st.write("**Momentum Indicators**")
                if 'rsi' in latest_indicators:
                    rsi_val = latest_indicators['rsi']
                    rsi_status = "Overbought" if rsi_val > 70 else "Oversold" if rsi_val < 30 else "Neutral"
                    st.write(f"RSI (14): {rsi_val:.2f} ({rsi_status})")
                
                if 'macd' in latest_indicators and 'macd_signal' in latest_indicators:
                    macd_val = latest_indicators['macd']
                    macd_signal_val = latest_indicators['macd_signal']
                    macd_trend = "Bullish" if macd_val > macd_signal_val else "Bearish"
                    st.write(f"MACD: {macd_val:.6f} ({macd_trend})")
            
            with col3:
                st.write("**Volatility Indicators**")
                if 'bb_upper' in latest_indicators and 'bb_lower' in latest_indicators:
                    bb_upper = latest_indicators['bb_upper']
                    bb_lower = latest_indicators['bb_lower']
                    current_price_val = historical_data['price'].iloc[-1]
                    
                    if current_price_val >= bb_upper:
                        bb_status = "Above Upper Band"
                    elif current_price_val <= bb_lower:
                        bb_status = "Below Lower Band"
                    else:
                        bb_status = "Within Bands"
                    
                    st.write(f"Bollinger Bands: {bb_status}")
                    st.write(f"Upper: ${bb_upper:.4f}")
                    st.write(f"Lower: ${bb_lower:.4f}")
        
        # Current trading signal
        if not signals.empty:
            st.markdown("---")
            st.subheader("🎯 Trading Signal")
            
            latest_signal = signals.iloc[-1]
            signal_type = latest_signal['signal']
            signal_strength = latest_signal['signal_strength']
            signal_reasons = latest_signal.get('signal_reasons', 'No specific reasons available')
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Color-coded signal display
                signal_colors = {"BUY": "green", "SELL": "red", "HOLD": "orange"}
                signal_color = signal_colors.get(signal_type, "gray")
                
                st.markdown(f"### Current Signal: :{signal_color}[{signal_type}]")
                st.metric("Signal Strength", f"{signal_strength:.2f}", delta=None)
            
            with col2:
                st.write("**Signal Analysis:**")
                st.write(signal_reasons)
                
                # Add recommendation based on signal
                if signal_type == "BUY" and signal_strength > 0.6:
                    st.success("💡 Strong buy opportunity detected!")
                elif signal_type == "SELL" and signal_strength > 0.6:
                    st.error("⚠️ Consider taking profits or reducing position!")
                elif signal_type == "HOLD":
                    st.info("📊 Hold current position and monitor market conditions.")
        
        st.markdown("---")
        
        # Main price chart with technical indicators
        st.subheader("📊 Price Chart with Technical Analysis")
        
        # Create subplot with secondary y-axis for volume
        if show_volume:
            fig = make_subplots(
                rows=3, cols=1,
                shared_xaxes=True,
                vertical_spacing=0.03,
                subplot_titles=('Price & Moving Averages', 'RSI', 'Volume'),
                row_heights=[0.6, 0.2, 0.2]
            )
        else:
            fig = make_subplots(
                rows=2, cols=1,
                shared_xaxes=True,
                vertical_spacing=0.05,
                subplot_titles=('Price & Moving Averages', 'RSI'),
                row_heights=[0.8, 0.2]
            )
        
        # Price line
        fig.add_trace(
            go.Scatter(
                x=historical_data['timestamp'],
                y=historical_data['price'],
                mode='lines',
                name='Price',
                line=dict(width=2, color='#1f77b4'),
                hovertemplate='<b>Price</b>: $%{y:.4f}<br><b>Date</b>: %{x}<extra></extra>'
            ),
            row=1, col=1
        )
        
        # Moving averages
        if 'sma_20' in indicators.columns:
            fig.add_trace(
                go.Scatter(
                    x=indicators['timestamp'],
                    y=indicators['sma_20'],
                    mode='lines',
                    name='SMA (20)',
                    line=dict(width=1, color='orange', dash='dash'),
                    hovertemplate='<b>SMA 20</b>: $%{y:.4f}<extra></extra>'
                ),
                row=1, col=1
            )
        
        if 'ema_12' in indicators.columns:
            fig.add_trace(
                go.Scatter(
                    x=indicators['timestamp'],
                    y=indicators['ema_12'],
                    mode='lines',
                    name='EMA (12)',
                    line=dict(width=1, color='green'),
                    hovertemplate='<b>EMA 12</b>: $%{y:.4f}<extra></extra>'
                ),
                row=1, col=1
            )
        
        if 'ema_26' in indicators.columns:
            fig.add_trace(
                go.Scatter(
                    x=indicators['timestamp'],
                    y=indicators['ema_26'],
                    mode='lines',
                    name='EMA (26)',
                    line=dict(width=1, color='red'),
                    hovertemplate='<b>EMA 26</b>: $%{y:.4f}<extra></extra>'
                ),
                row=1, col=1
            )
        
        # Bollinger Bands
        if 'bb_upper' in indicators.columns and 'bb_lower' in indicators.columns:
            fig.add_trace(
                go.Scatter(
                    x=indicators['timestamp'],
                    y=indicators['bb_upper'],
                    mode='lines',
                    name='BB Upper',
                    line=dict(width=1, color='purple', dash='dot'),
                    showlegend=False,
                    hovertemplate='<b>BB Upper</b>: $%{y:.4f}<extra></extra>'
                ),
                row=1, col=1
            )
            
            fig.add_trace(
                go.Scatter(
                    x=indicators['timestamp'],
                    y=indicators['bb_lower'],
                    mode='lines',
                    name='BB Lower',
                    line=dict(width=1, color='purple', dash='dot'),
                    fill='tonexty',
                    fillcolor='rgba(128,0,128,0.1)',
                    hovertemplate='<b>BB Lower</b>: $%{y:.4f}<extra></extra>'
                ),
                row=1, col=1
            )
        
        # Buy/Sell signals
        if not signals.empty:
            buy_signals = signals[signals['signal'] == 'BUY']
            sell_signals = signals[signals['signal'] == 'SELL']
            
            if not buy_signals.empty:
                # Merge with price data
                buy_with_price = buy_signals.merge(
                    historical_data[['timestamp', 'price']], 
                    on='timestamp', 
                    how='left'
                )
                
                fig.add_trace(
                    go.Scatter(
                        x=buy_with_price['timestamp'],
                        y=buy_with_price['price'],
                        mode='markers',
                        name='Buy Signal',
                        marker=dict(
                            color='green',
                            size=12,
                            symbol='triangle-up',
                            line=dict(width=2, color='darkgreen')
                        ),
                        hovertemplate='<b>BUY SIGNAL</b><br>Price: $%{y:.4f}<br>Date: %{x}<extra></extra>'
                    ),
                    row=1, col=1
                )
            
            if not sell_signals.empty:
                sell_with_price = sell_signals.merge(
                    historical_data[['timestamp', 'price']], 
                    on='timestamp', 
                    how='left'
                )
                
                fig.add_trace(
                    go.Scatter(
                        x=sell_with_price['timestamp'],
                        y=sell_with_price['price'],
                        mode='markers',
                        name='Sell Signal',
                        marker=dict(
                            color='red',
                            size=12,
                            symbol='triangle-down',
                            line=dict(width=2, color='darkred')
                        ),
                        hovertemplate='<b>SELL SIGNAL</b><br>Price: $%{y:.4f}<br>Date: %{x}<extra></extra>'
                    ),
                    row=1, col=1
                )
        
        # RSI subplot
        if 'rsi' in indicators.columns:
            fig.add_trace(
                go.Scatter(
                    x=indicators['timestamp'],
                    y=indicators['rsi'],
                    mode='lines',
                    name='RSI',
                    line=dict(width=2, color='purple'),
                    hovertemplate='<b>RSI</b>: %{y:.2f}<extra></extra>'
                ),
                row=2, col=1
            )
            
            # RSI reference lines
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
            fig.add_hline(y=50, line_dash="dot", line_color="gray", row=2, col=1)
        
        # Volume subplot (if enabled)
        if show_volume:
            # Note: CoinGecko doesn't provide historical volume in the basic endpoint
            # We'll show a placeholder or calculate approximate volume
            try:
                # Try to add volume bars (this might not work with all data sources)
                fig.add_trace(
                    go.Bar(
                        x=historical_data['timestamp'],
                        y=[1000000] * len(historical_data),  # Placeholder volume
                        name='Volume',
                        marker_color='lightblue',
                        opacity=0.7,
                        hovertemplate='<b>Volume</b>: %{y:,.0f}<extra></extra>'
                    ),
                    row=3, col=1
                )
            except:
                pass
        
        # Update layout
        fig.update_layout(
            title=f"{selected_coin.replace('-', ' ').title()} Technical Analysis - {time_period}",
            height=800 if show_volume else 600,
            showlegend=True,
            hovermode='x unified',
            legend=dict(
                yanchor="top",
                y=0.99,
                xanchor="left",
                x=0.01
            )
        )
        
        # Update y-axis labels
        fig.update_yaxes(title_text="Price (USD)", row=1, col=1)
        fig.update_yaxes(title_text="RSI", range=[0, 100], row=2, col=1)
        if show_volume:
            fig.update_yaxes(title_text="Volume", row=3, col=1)
        
        # Update x-axis
        fig.update_xaxes(title_text="Date", row=fig._get_subplot_rows(), col=1)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # MACD Chart
        if 'macd' in indicators.columns and 'macd_signal' in indicators.columns:
            st.subheader("📊 MACD Indicator")
            
            fig_macd = go.Figure()
            
            # MACD line
            fig_macd.add_trace(go.Scatter(
                x=indicators['timestamp'],
                y=indicators['macd'],
                mode='lines',
                name='MACD',
                line=dict(width=2, color='blue')
            ))
            
            # MACD Signal line
            fig_macd.add_trace(go.Scatter(
                x=indicators['timestamp'],
                y=indicators['macd_signal'],
                mode='lines',
                name='Signal',
                line=dict(width=2, color='red')
            ))
            
            # MACD Histogram
            if 'macd_histogram' in indicators.columns:
                colors = ['green' if val >= 0 else 'red' for val in indicators['macd_histogram']]
                fig_macd.add_trace(go.Bar(
                    x=indicators['timestamp'],
                    y=indicators['macd_histogram'],
                    name='Histogram',
                    marker_color=colors,
                    opacity=0.7
                ))
            
            fig_macd.update_layout(
                title="MACD (Moving Average Convergence Divergence)",
                xaxis_title="Date",
                yaxis_title="MACD",
                height=400
            )
            
            st.plotly_chart(fig_macd, use_container_width=True)
        
        # Recent signals table
        if not signals.empty:
            st.subheader("📋 Recent Trading Signals")
            
            recent_signals = signals.tail(10).copy()
            recent_signals['timestamp'] = recent_signals['timestamp'].dt.strftime('%Y-%m-%d %H:%M')
            
            # Style the signals
            def style_signal_table(val):
                if val == 'BUY':
                    return 'background-color: #90EE90; color: black; font-weight: bold'
                elif val == 'SELL':
                    return 'background-color: #FFB6C1; color: black; font-weight: bold'
                else:
                    return 'background-color: #FFFFE0; color: black'
            
            styled_signals = recent_signals.style.applymap(style_signal_table, subset=['signal'])
            st.dataframe(styled_signals, use_container_width=True, hide_index=True)
        
        # Support and Resistance levels
        st.subheader("🎯 Support & Resistance Levels")
        
        try:
            sr_levels = ta.calculate_support_resistance(historical_data)
            if not sr_levels.empty:
                support_levels = sr_levels[sr_levels['type'] == 'support']['level'].tail(3)
                resistance_levels = sr_levels[sr_levels['type'] == 'resistance']['level'].tail(3)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Support Levels:**")
                    for level in support_levels:
                        st.write(f"${level:.4f}")
                
                with col2:
                    st.write("**Resistance Levels:**")
                    for level in resistance_levels:
                        st.write(f"${level:.4f}")
            else:
                st.info("Unable to calculate support and resistance levels for this timeframe.")
        except Exception as e:
            st.info("Support and resistance calculation not available.")
        
    except Exception as e:
        st.error(f"Error performing technical analysis: {str(e)}")
        st.info("Please try selecting a different cryptocurrency or time period.")
