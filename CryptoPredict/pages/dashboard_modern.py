import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np

def create_modern_metric_card(title, value, delta=None, delta_color="normal", icon="📊"):
    """Create a modern-looking metric card"""
    delta_html = ""
    if delta is not None:
        color = "#10b981" if delta_color == "normal" and delta >= 0 else "#ef4444" if delta_color == "normal" else "#f59e0b"
        arrow = "↗" if delta >= 0 else "↘"
        delta_html = f"""
        <div style="color: {color}; font-size: 0.9rem; margin-top: 0.5rem;">
            {arrow} {delta}
        </div>
        """
    
    return f"""
    <div class="metric-card" style="
        background: rgba(255, 255, 255, 0.95);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        border: 1px solid rgba(255,255,255,0.2);
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
        margin-bottom: 1rem;
    ">
        <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
            <span style="font-size: 1.5rem; margin-right: 0.5rem;">{icon}</span>
            <h4 style="margin: 0; color: #374151; font-weight: 600;">{title}</h4>
        </div>
        <div style="font-size: 2rem; font-weight: 700; color: #1f2937; margin: 0.5rem 0;">
            {value}
        </div>
        {delta_html}
    </div>
    """

def create_price_chart(data, title="Price Chart"):
    """Create a modern price chart with gradients"""
    fig = go.Figure()
    
    # Add candlestick or line chart
    if 'open' in data.columns:
        fig.add_trace(go.Candlestick(
            x=data.index,
            open=data['open'],
            high=data['high'],
            low=data['low'],
            close=data['close'],
            name="Price"
        ))
    else:
        fig.add_trace(go.Scatter(
            x=data.index,
            y=data['price'],
            mode='lines',
            name='Price',
            line=dict(
                color='#3b82f6',
                width=3
            ),
            fill='tonexty',
            fillcolor='rgba(59, 130, 246, 0.1)'
        ))
    
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=20, color='#1f2937', family="Arial Black")
        ),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(255,255,255,0.95)',
        font=dict(color='#374151'),
        xaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            showgrid=True,
            zeroline=False
        ),
        yaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            showgrid=True,
            zeroline=False
        ),
        margin=dict(l=20, r=20, t=60, b=20),
        height=400
    )
    
    return fig

def show_modern_dashboard(crypto_api, selected_coins):
    """Display modern dashboard with enhanced UI"""
    
    # Hero section with market overview
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(16, 185, 129, 0.1) 100%);
        border-radius: 20px;
        padding: 2rem;
        margin: 2rem 0;
        border: 1px solid rgba(255,255,255,0.2);
        backdrop-filter: blur(10px);
    ">
        <h2 style="margin: 0 0 1rem 0; color: #1f2937; font-weight: 700;">
            📊 Market Dashboard
        </h2>
        <p style="margin: 0; color: #6b7280; font-size: 1.1rem;">
            Real-time cryptocurrency market analysis and insights
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    try:
        # Fetch market data
        market_data = crypto_api.get_market_data(selected_coins)
        
        if market_data.empty:
            st.error("Unable to fetch market data. Please check your internet connection.")
            return
        
        # Market overview metrics
        st.markdown("### 🌟 Market Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_market_cap = market_data['market_cap'].sum()
            market_cap_str = f"${total_market_cap/1e12:.2f}T" if total_market_cap > 1e12 else f"${total_market_cap/1e9:.2f}B"
            st.markdown(
                create_modern_metric_card("Market Cap", market_cap_str, icon="💰"),
                unsafe_allow_html=True
            )
        
        with col2:
            avg_change = market_data['price_change_percentage_24h'].mean()
            change_str = f"{avg_change:+.2f}%"
            st.markdown(
                create_modern_metric_card("Avg 24h Change", change_str, avg_change, icon="📈"),
                unsafe_allow_html=True
            )
        
        with col3:
            total_volume = market_data['total_volume'].sum()
            volume_str = f"${total_volume/1e9:.2f}B" if total_volume > 1e9 else f"${total_volume/1e6:.2f}M"
            st.markdown(
                create_modern_metric_card("24h Volume", volume_str, icon="💹"),
                unsafe_allow_html=True
            )
        
        with col4:
            trending_up = len(market_data[market_data['price_change_percentage_24h'] > 0])
            trending_str = f"{trending_up}/{len(market_data)}"
            st.markdown(
                create_modern_metric_card("Trending Up", trending_str, icon="🚀"),
                unsafe_allow_html=True
            )
        
        st.markdown("---")
        
        # Top performers section
        st.markdown("### 🏆 Top Performers")
        
        # Sort by 24h change
        top_performers = market_data.nlargest(3, 'price_change_percentage_24h')
        
        perf_col1, perf_col2, perf_col3 = st.columns(3)
        
        for i, (_, coin) in enumerate(top_performers.iterrows()):
            col = [perf_col1, perf_col2, perf_col3][i]
            
            with col:
                # Create performance card
                change_24h = coin['price_change_percentage_24h']
                color = "#10b981" if change_24h >= 0 else "#ef4444"
                
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, {color}15 0%, {color}05 100%);
                    border: 2px solid {color}30;
                    border-radius: 16px;
                    padding: 1.5rem;
                    text-align: center;
                    transition: transform 0.3s ease;
                ">
                    <h3 style="margin: 0 0 0.5rem 0; color: #1f2937; font-weight: 700;">
                        {coin['name']}
                    </h3>
                    <div style="font-size: 1.5rem; font-weight: 600; color: #1f2937; margin: 0.5rem 0;">
                        ${coin['current_price']:.4f}
                    </div>
                    <div style="color: {color}; font-size: 1.2rem; font-weight: 600;">
                        {change_24h:+.2f}%
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Interactive price charts
        st.markdown("### 📈 Price Charts")
        
        # Create tabs for different coins
        if len(selected_coins) > 1:
            chart_tabs = st.tabs([coin.title() for coin in selected_coins])
            
            for i, coin_id in enumerate(selected_coins):
                with chart_tabs[i]:
                    try:
                        # Get historical data for chart
                        historical_data = crypto_api.get_historical_data(coin_id, days=30)
                        
                        if not historical_data.empty:
                            # Create modern chart
                            chart_fig = create_price_chart(
                                historical_data, 
                                f"{coin_id.title()} - 30 Day Price History"
                            )
                            st.plotly_chart(chart_fig, use_container_width=True)
                            
                            # Add coin stats
                            coin_data = market_data[market_data['id'] == coin_id].iloc[0]
                            
                            stat_col1, stat_col2, stat_col3 = st.columns(3)
                            
                            with stat_col1:
                                st.metric("Current Price", f"${coin_data['current_price']:.4f}")
                            
                            with stat_col2:
                                st.metric(
                                    "24h Change", 
                                    f"{coin_data['price_change_percentage_24h']:.2f}%",
                                    delta=f"{coin_data['price_change_percentage_24h']:.2f}%"
                                )
                            
                            with stat_col3:
                                market_cap = coin_data['market_cap']
                                cap_str = f"${market_cap/1e9:.2f}B" if market_cap > 1e9 else f"${market_cap/1e6:.2f}M"
                                st.metric("Market Cap", cap_str)
                        
                        else:
                            st.warning(f"Unable to load chart data for {coin_id}")
                    
                    except Exception as e:
                        st.error(f"Error loading chart for {coin_id}: {str(e)}")
        else:
            # Single coin view
            coin_id = selected_coins[0]
            try:
                historical_data = crypto_api.get_historical_data(coin_id, days=30)
                
                if not historical_data.empty:
                    chart_fig = create_price_chart(
                        historical_data, 
                        f"{coin_id.title()} - 30 Day Price History"
                    )
                    st.plotly_chart(chart_fig, use_container_width=True)
                else:
                    st.warning("Unable to load chart data")
            
            except Exception as e:
                st.error(f"Error loading chart: {str(e)}")
        
        # Market analysis summary
        st.markdown("---")
        st.markdown("### 🔍 Market Analysis")
        
        analysis_container = st.container()
        with analysis_container:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("""
                <div style="
                    background: rgba(59, 130, 246, 0.1);
                    border-left: 4px solid #3b82f6;
                    border-radius: 8px;
                    padding: 1rem;
                    margin: 1rem 0;
                ">
                    <h4 style="color: #1f2937; margin: 0 0 0.5rem 0;">📊 Market Sentiment</h4>
                    <p style="color: #374151; margin: 0;">
                        Based on current price movements and volume analysis across selected cryptocurrencies.
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                # Calculate market sentiment
                positive_coins = len(market_data[market_data['price_change_percentage_24h'] > 0])
                total_coins = len(market_data)
                sentiment_ratio = positive_coins / total_coins
                
                if sentiment_ratio >= 0.7:
                    sentiment = "🟢 Bullish"
                    sentiment_color = "#10b981"
                elif sentiment_ratio >= 0.4:
                    sentiment = "🟡 Neutral"
                    sentiment_color = "#f59e0b"
                else:
                    sentiment = "🔴 Bearish"
                    sentiment_color = "#ef4444"
                
                st.markdown(f"""
                <div style="text-align: center; padding: 1rem;">
                    <div style="font-size: 2rem; color: {sentiment_color}; font-weight: 700;">
                        {sentiment}
                    </div>
                    <div style="color: #6b7280; margin-top: 0.5rem;">
                        {positive_coins} of {total_coins} coins trending up
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                # Volume analysis
                high_volume_coins = market_data[market_data['total_volume'] > market_data['total_volume'].median()]
                
                st.markdown("""
                <div style="
                    background: rgba(16, 185, 129, 0.1);
                    border-left: 4px solid #10b981;
                    border-radius: 8px;
                    padding: 1rem;
                    margin: 1rem 0;
                ">
                    <h4 style="color: #1f2937; margin: 0 0 0.5rem 0;">💹 Volume Analysis</h4>
                    <p style="color: #374151; margin: 0;">
                        Trading volume indicates market interest and liquidity levels.
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div style="text-align: center; padding: 1rem;">
                    <div style="font-size: 1.5rem; color: #3b82f6; font-weight: 600;">
                        High Volume: {len(high_volume_coins)} coins
                    </div>
                    <div style="color: #6b7280; margin-top: 0.5rem;">
                        Above median trading volume
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    except Exception as e:
        st.error(f"Dashboard error: {str(e)}")
        st.info("Please check your internet connection or try refreshing the page.")