import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

def show_dashboard(crypto_api, ta, selected_coins):
    """Display the main dashboard with market overview and key metrics"""
    
    st.header("📊 Market Dashboard")
    
    # Get current prices and market data
    try:
        market_data = crypto_api.get_market_data(selected_coins)
        
        if market_data.empty:
            st.error("Unable to fetch market data. Please check your internet connection or try again later.")
            return
        
        # Global market metrics
        global_data = crypto_api.get_global_market_data()
        
        # Top metrics row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if global_data:
                total_market_cap = global_data.get('total_market_cap_usd', 0)
                st.metric(
                    "Global Market Cap",
                    f"${total_market_cap/1e12:.2f}T" if total_market_cap > 1e12 else f"${total_market_cap/1e9:.1f}B",
                    delta=None
                )
            else:
                portfolio_market_cap = market_data['market_cap'].sum()
                st.metric(
                    "Portfolio Market Cap",
                    f"${portfolio_market_cap/1e9:.1f}B" if portfolio_market_cap > 1e9 else f"${portfolio_market_cap/1e6:.1f}M",
                    delta=None
                )
        
        with col2:
            avg_change = market_data['price_change_percentage_24h'].mean()
            st.metric(
                "Avg 24h Change",
                f"{avg_change:.2f}%",
                delta=f"{avg_change:.2f}%",
                delta_color="normal"
            )
        
        with col3:
            if global_data:
                btc_dominance = global_data.get('bitcoin_dominance', 0)
                st.metric(
                    "BTC Dominance",
                    f"{btc_dominance:.1f}%",
                    delta=None
                )
            else:
                total_volume = market_data['total_volume'].sum()
                st.metric(
                    "24h Volume",
                    f"${total_volume/1e9:.1f}B" if total_volume > 1e9 else f"${total_volume/1e6:.1f}M",
                    delta=None
                )
        
        with col4:
            gainers = len(market_data[market_data['price_change_percentage_24h'] > 0])
            losers = len(market_data) - gainers
            st.metric(
                "Gainers vs Losers",
                f"{gainers} : {losers}",
                delta=f"+{gainers-losers}" if gainers > losers else f"{gainers-losers}" if gainers < losers else "0"
            )
        
        st.markdown("---")
        
        # Market overview table with signals
        st.subheader("💰 Market Overview & Trading Signals")
        
        # Create enhanced market data with signals
        enhanced_data = []
        
        for _, coin in market_data.iterrows():
            try:
                # Get basic signal (simplified for performance)
                signal = "ANALYZING..."
                signal_strength = 0.0
                
                # Try to get a quick signal based on price action and RSI
                try:
                    historical_data = crypto_api.get_historical_data(coin['id'], days=7)
                    if not historical_data.empty and len(historical_data) >= 5:
                        # Quick RSI calculation for signal
                        prices = historical_data['price'].tail(14)  # Last 14 days for RSI
                        if len(prices) >= 5:
                            # Simple momentum-based signal
                            recent_change = (prices.iloc[-1] - prices.iloc[-3]) / prices.iloc[-3] * 100
                            price_trend = "UP" if recent_change > 2 else "DOWN" if recent_change < -2 else "SIDEWAYS"
                            
                            rsi_approx = 50 + (recent_change * 2)  # Rough RSI approximation
                            rsi_approx = max(0, min(100, rsi_approx))
                            
                            if rsi_approx < 35 and coin['price_change_percentage_24h'] < -5:
                                signal = "BUY"
                                signal_strength = 0.7
                            elif rsi_approx > 65 and coin['price_change_percentage_24h'] > 5:
                                signal = "SELL"
                                signal_strength = 0.7
                            elif abs(recent_change) < 1:
                                signal = "HOLD"
                                signal_strength = 0.3
                            else:
                                signal = "WATCH"
                                signal_strength = 0.5
                        else:
                            signal = "HOLD"
                            signal_strength = 0.3
                    else:
                        signal = "NO DATA"
                        signal_strength = 0.0
                        
                except Exception:
                    signal = "ERROR"
                    signal_strength = 0.0
                
                # Format market cap and volume
                market_cap_formatted = f"${coin['market_cap']/1e9:.1f}B" if coin['market_cap'] > 1e9 else f"${coin['market_cap']/1e6:.1f}M"
                volume_formatted = f"${coin['total_volume']/1e9:.1f}B" if coin['total_volume'] > 1e9 else f"${coin['total_volume']/1e6:.1f}M"
                
                enhanced_data.append({
                    'Rank': coin.get('market_cap_rank', 'N/A'),
                    'Symbol': coin['symbol'].upper(),
                    'Name': coin['name'],
                    'Price': f"${coin['current_price']:,.4f}",
                    '24h Change': f"{coin['price_change_percentage_24h']:.2f}%",
                    'Market Cap': market_cap_formatted,
                    'Volume (24h)': volume_formatted,
                    'Signal': signal,
                    'Strength': f"{signal_strength:.1f}"
                })
                
            except Exception as e:
                enhanced_data.append({
                    'Rank': coin.get('market_cap_rank', 'N/A'),
                    'Symbol': coin['symbol'].upper(),
                    'Name': coin['name'],
                    'Price': f"${coin['current_price']:,.4f}",
                    '24h Change': f"{coin['price_change_percentage_24h']:.2f}%",
                    'Market Cap': f"${coin['market_cap']:,.0f}",
                    'Volume (24h)': f"${coin['total_volume']:,.0f}",
                    'Signal': "ERROR",
                    'Strength': "0.0"
                })
        
        # Display the enhanced data table
        enhanced_df = pd.DataFrame(enhanced_data)
        
        # Style the table
        def style_signals(val):
            if val == 'BUY':
                return 'background-color: #90EE90; color: black; font-weight: bold'
            elif val == 'SELL':
                return 'background-color: #FFB6C1; color: black; font-weight: bold'
            elif val == 'HOLD':
                return 'background-color: #FFFFE0; color: black'
            elif val == 'WATCH':
                return 'background-color: #E6E6FA; color: black'
            else:
                return 'background-color: #F0F0F0; color: gray'
        
        def style_change(val):
            try:
                num_val = float(val.replace('%', ''))
                if num_val > 0:
                    return 'color: green; font-weight: bold'
                elif num_val < 0:
                    return 'color: red; font-weight: bold'
                else:
                    return 'color: gray'
            except:
                return ''
        
        styled_df = enhanced_df.style.applymap(style_signals, subset=['Signal'])
        styled_df = styled_df.applymap(style_change, subset=['24h Change'])
        
        st.dataframe(styled_df, use_container_width=True, hide_index=True)
        
        # Signal summary
        signal_counts = enhanced_df['Signal'].value_counts()
        if not signal_counts.empty:
            st.subheader("📈 Signal Summary")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                buy_count = signal_counts.get('BUY', 0)
                st.metric("🟢 BUY Signals", buy_count)
            
            with col2:
                sell_count = signal_counts.get('SELL', 0)
                st.metric("🔴 SELL Signals", sell_count)
            
            with col3:
                hold_count = signal_counts.get('HOLD', 0)
                st.metric("🟡 HOLD Signals", hold_count)
            
            with col4:
                watch_count = signal_counts.get('WATCH', 0)
                st.metric("🔵 WATCH Signals", watch_count)
        
        st.markdown("---")
        
        # Price charts for selected coins
        st.subheader("📊 Price Charts (Last 7 Days)")
        
        # Show charts for up to 6 coins in a 2x3 grid
        coins_to_chart = selected_coins[:6]
        
        if len(coins_to_chart) <= 3:
            cols = st.columns(len(coins_to_chart))
        else:
            # Create two rows
            cols1 = st.columns(3)
            if len(coins_to_chart) > 3:
                cols2 = st.columns(len(coins_to_chart) - 3)
            cols = cols1 + (cols2 if len(coins_to_chart) > 3 else [])
        
        for i, coin_id in enumerate(coins_to_chart):
            with cols[i]:
                try:
                    historical_data = crypto_api.get_historical_data(coin_id, days=7)
                    if not historical_data.empty:
                        coin_info = market_data[market_data['id'] == coin_id].iloc[0]
                        coin_name = coin_info['name']
                        current_price = coin_info['current_price']
                        change_24h = coin_info['price_change_percentage_24h']
                        
                        # Create mini chart
                        fig = go.Figure()
                        fig.add_trace(go.Scatter(
                            x=historical_data['timestamp'],
                            y=historical_data['price'],
                            mode='lines',
                            name=coin_name,
                            line=dict(
                                width=2,
                                color='green' if change_24h >= 0 else 'red'
                            ),
                            fill='tonexty' if change_24h >= 0 else None,
                            fillcolor='rgba(0,255,0,0.1)' if change_24h >= 0 else 'rgba(255,0,0,0.1)'
                        ))
                        
                        fig.update_layout(
                            title=f"{coin_name}<br>${current_price:.4f} ({change_24h:+.2f}%)",
                            title_font_size=12,
                            xaxis_title="",
                            yaxis_title="",
                            height=250,
                            showlegend=False,
                            margin=dict(l=20, r=20, t=50, b=20),
                            xaxis=dict(showgrid=False, showticklabels=False),
                            yaxis=dict(showgrid=True, gridwidth=1, gridcolor='lightgray')
                        )
                        
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.error(f"No data for {coin_id}")
                        
                except Exception as e:
                    st.error(f"Chart error for {coin_id}: {str(e)}")
        
        # Market sentiment indicator
        st.markdown("---")
        st.subheader("🎯 Market Sentiment")
        
        # Calculate overall sentiment
        positive_changes = len(market_data[market_data['price_change_percentage_24h'] > 0])
        total_coins = len(market_data)
        sentiment_ratio = positive_changes / total_coins if total_coins > 0 else 0.5
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if sentiment_ratio >= 0.6:
                sentiment = "🟢 BULLISH"
                sentiment_color = "green"
            elif sentiment_ratio <= 0.4:
                sentiment = "🔴 BEARISH"
                sentiment_color = "red"
            else:
                sentiment = "🟡 NEUTRAL"
                sentiment_color = "orange"
            
            st.markdown(f"### Overall Sentiment: :{sentiment_color}[{sentiment}]")
        
        with col2:
            st.metric("Positive Momentum", f"{positive_changes}/{total_coins}", 
                     delta=f"{sentiment_ratio*100:.1f}%")
        
        with col3:
            fear_greed_score = int(sentiment_ratio * 100)
            if fear_greed_score >= 75:
                fear_greed = "Extreme Greed"
            elif fear_greed_score >= 55:
                fear_greed = "Greed"
            elif fear_greed_score >= 45:
                fear_greed = "Neutral"
            elif fear_greed_score >= 25:
                fear_greed = "Fear"
            else:
                fear_greed = "Extreme Fear"
            
            st.metric("Fear & Greed Index", fear_greed_score, delta=fear_greed)
        
    except Exception as e:
        st.error(f"Error loading dashboard: {str(e)}")
        st.info("Please check your internet connection and try again.")
