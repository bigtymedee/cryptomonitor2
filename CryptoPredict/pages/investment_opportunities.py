import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time

# Import our utilities
from utils.crypto_api import CryptoAPI
from utils.investment_analyzer import InvestmentAnalyzer

def show_investment_opportunities():
    """Investment Opportunities page with best returns and shitcoin analysis"""
    
    st.title("🚀 Investment Opportunities")
    st.markdown("Find the best cryptocurrency investments based on analysis of returns, momentum, and market conditions.")
    
    # Initialize services
    if 'crypto_api' not in st.session_state:
        st.session_state.crypto_api = CryptoAPI()
    if 'investment_analyzer' not in st.session_state:
        st.session_state.investment_analyzer = InvestmentAnalyzer(st.session_state.crypto_api)
    
    # Sidebar controls
    st.sidebar.header("Analysis Settings")
    
    analysis_type = st.sidebar.selectbox(
        "Analysis Type",
        ["Top Performers", "Shitcoins", "Complete Analysis", "Market Sentiment"]
    )
    
    timeframe = st.sidebar.selectbox(
        "Timeframe",
        ["7 days", "30 days", "90 days"],
        index=1
    )
    
    timeframe_days = {"7 days": 7, "30 days": 30, "90 days": 90}[timeframe]
    
    # Auto-refresh option
    auto_refresh = st.sidebar.checkbox("Auto-refresh (60s)", value=False)
    
    if auto_refresh:
        # Auto-refresh every 60 seconds
        time.sleep(1)
        st.rerun()
    
    # Refresh button
    if st.sidebar.button("🔄 Refresh Analysis", type="primary"):
        if 'investment_data' in st.session_state:
            del st.session_state.investment_data
        st.rerun()
    
    # Load investment data (cached)
    if 'investment_data' not in st.session_state:
        with st.spinner("Analyzing investment opportunities..."):
            st.session_state.investment_data = st.session_state.investment_analyzer.get_investment_opportunities()
    
    investment_data = st.session_state.investment_data
    
    # Display based on selected analysis type
    if analysis_type == "Top Performers":
        show_top_performers(investment_data['top_performers'], timeframe_days)
    elif analysis_type == "Shitcoins":
        show_shitcoins(investment_data['shitcoins'])
    elif analysis_type == "Complete Analysis":
        show_complete_analysis(investment_data, timeframe_days)
    elif analysis_type == "Market Sentiment":
        show_market_sentiment(investment_data)

def show_top_performers(top_performers_df, timeframe_days):
    """Show top performing coins analysis"""
    
    st.header("💎 Best Investment Opportunities")
    st.markdown("High-quality cryptocurrencies with strong fundamentals and growth potential.")
    
    if top_performers_df.empty:
        st.warning("No investment data available. API might be rate limited. Please try again in a moment.")
        return
    
    # Investment overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        strong_buys = len(top_performers_df[top_performers_df['recommendation'] == 'STRONG BUY'])
        st.metric("Strong Buy Signals", strong_buys)
    
    with col2:
        avg_score = top_performers_df['investment_score'].mean()
        st.metric("Avg Investment Score", f"{avg_score:.1f}/10")
    
    with col3:
        top_return = top_performers_df['potential_return'].max()
        st.metric("Highest Potential", f"{top_return:.1f}%")
    
    with col4:
        total_analyzed = len(top_performers_df)
        st.metric("Coins Analyzed", total_analyzed)
    
    # Top 3 recommendations
    st.subheader("🥇 Top 3 Recommendations")
    
    if len(top_performers_df) >= 3:
        top_3 = top_performers_df.head(3)
        
        for i, (_, coin) in enumerate(top_3.iterrows()):
            with st.container():
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    # Get platform information
                    try:
                        platforms = st.session_state.crypto_api.get_coin_platforms(coin['symbol'])
                        top_platforms = [p['name'] for p in platforms[:3]]
                        platform_text = ', '.join(top_platforms) if top_platforms else 'Binance, Coinbase, KuCoin'
                    except:
                        platform_text = 'Binance, Coinbase, KuCoin'
                    
                    st.markdown(f"""
                    **#{i+1} {coin['name']} ({coin['symbol'].upper()})**  
                    💰 Price: ${coin['current_price']:.4f}  
                    📊 Investment Score: {coin['investment_score']:.1f}/10  
                    🎯 Potential Return: {coin['potential_return']:.1f}%  
                    🏪 Available on: {platform_text}
                    """)
                
                with col2:
                    recommendation_color = {
                        'STRONG BUY': 'green',
                        'BUY': 'lightgreen', 
                        'HOLD': 'orange',
                        'WEAK BUY': 'yellow',
                        'AVOID': 'red'
                    }
                    color = recommendation_color.get(coin['recommendation'], 'gray')
                    st.markdown(f"<span style='color: {color}; font-weight: bold; font-size: 18px'>{coin['recommendation']}</span>", unsafe_allow_html=True)
                
                st.divider()
    
    # Investment Score Chart
    st.subheader("📈 Investment Score Analysis")
    
    fig = px.bar(
        top_performers_df.head(10),
        x='symbol',
        y='investment_score',
        color='recommendation',
        title='Investment Scores by Coin',
        hover_data=['name', 'current_price', 'potential_return']
    )
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)
    
    # Detailed analysis table
    st.subheader("📋 Detailed Analysis")
    
    # Format the dataframe for display
    display_df = top_performers_df.copy()
    display_df['Current Price'] = display_df['current_price'].apply(lambda x: f"${x:.4f}")
    display_df['Market Cap'] = display_df['market_cap'].apply(lambda x: f"${x/1e9:.2f}B")
    display_df['24h Change'] = display_df['price_change_percentage_24h'].apply(lambda x: f"{x:.2f}%")
    display_df['Investment Score'] = display_df['investment_score'].apply(lambda x: f"{x:.1f}/10")
    display_df['Potential Return'] = display_df['potential_return'].apply(lambda x: f"{x:.1f}%")
    
    st.dataframe(
        display_df[['name', 'symbol', 'Current Price', 'Market Cap', '24h Change', 
                   'Investment Score', 'recommendation', 'Potential Return']],
        use_container_width=True
    )

def show_shitcoins(shitcoins_df):
    """Show shitcoin analysis"""
    
    st.header("🎲 Shitcoin Opportunities")
    st.markdown("High-risk, high-reward small-cap cryptocurrencies with explosive potential.")
    
    st.warning("⚠️ **High Risk Warning**: These are highly speculative investments. Only invest what you can afford to lose!")
    
    if shitcoins_df.empty:
        st.warning("No shitcoin data available. API might be rate limited. Please try again in a moment.")
        return
    
    # Shitcoin metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        high_potential = len(shitcoins_df[shitcoins_df['recommendation'] == 'HIGH POTENTIAL'])
        st.metric("High Potential", high_potential)
    
    with col2:
        extreme_risk = len(shitcoins_df[shitcoins_df['risk_level'] == 'EXTREME'])
        st.metric("Extreme Risk", extreme_risk)
    
    with col3:
        max_return = shitcoins_df['potential_return'].max()
        st.metric("Max Potential", f"{max_return:.0f}%")
    
    with col4:
        avg_market_cap = shitcoins_df['market_cap'].mean()
        st.metric("Avg Market Cap", f"${avg_market_cap/1e6:.1f}M")
    
    # Risk distribution
    st.subheader("🎯 Risk Level Distribution")
    
    risk_counts = shitcoins_df['risk_level'].value_counts()
    fig = px.pie(
        values=risk_counts.values,
        names=risk_counts.index,
        title="Risk Level Distribution",
        color_discrete_map={
            'EXTREME': '#ff0000',
            'HIGH': '#ff6600', 
            'MEDIUM': '#ffcc00',
            'LOW': '#00cc00'
        }
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Top shitcoin picks
    st.subheader("🚀 Top Shitcoin Picks")
    
    # Filter for best opportunities
    top_shitcoins = shitcoins_df[
        (shitcoins_df['recommendation'].isin(['HIGH POTENTIAL', 'MODERATE POTENTIAL'])) &
        (shitcoins_df['total_volume'] >= 50000)  # Ensure some liquidity
    ].head(5)
    
    for i, (_, coin) in enumerate(top_shitcoins.iterrows()):
        with st.expander(f"#{i+1} {coin['name']} ({coin['symbol'].upper()}) - {coin['recommendation']}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                **Price:** ${coin['current_price']:.6f}  
                **Market Cap:** ${coin['market_cap']/1e6:.2f}M  
                **24h Volume:** ${coin['total_volume']/1e3:.0f}K  
                **24h Change:** {coin['price_change_percentage_24h']:.2f}%  
                """)
            
            with col2:
                st.markdown(f"""
                **Shitcoin Score:** {coin['shitcoin_score']:.1f}/10  
                **Risk Level:** {coin['risk_level']}  
                **Potential Return:** {coin['potential_return']:.0f}%  
                **Volatility Score:** {coin['volatility_score']:.1f}/10  
                """)
    
    # Shitcoin score vs potential return
    st.subheader("📊 Score vs Potential Return")
    
    fig = px.scatter(
        shitcoins_df.head(20),
        x='shitcoin_score',
        y='potential_return',
        color='risk_level',
        size='total_volume',
        hover_data=['name', 'symbol', 'current_price'],
        title='Shitcoin Score vs Potential Return'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Full shitcoin table
    st.subheader("📋 All Shitcoin Analysis")
    
    # Format shitcoin dataframe
    display_df = shitcoins_df.copy()
    display_df['Price'] = display_df['current_price'].apply(lambda x: f"${x:.6f}")
    display_df['Market Cap'] = display_df['market_cap'].apply(lambda x: f"${x/1e6:.2f}M")
    display_df['Volume'] = display_df['total_volume'].apply(lambda x: f"${x/1e3:.0f}K")
    display_df['24h Change'] = display_df['price_change_percentage_24h'].apply(lambda x: f"{x:.2f}%")
    display_df['Score'] = display_df['shitcoin_score'].apply(lambda x: f"{x:.1f}/10")
    display_df['Potential'] = display_df['potential_return'].apply(lambda x: f"{x:.0f}%")
    
    # Color code by recommendation
    def color_recommendation(val):
        colors = {
            'HIGH POTENTIAL': 'background-color: #00ff00',
            'MODERATE POTENTIAL': 'background-color: #ffff00',
            'SPECULATIVE': 'background-color: #ffa500',
            'HIGH RISK': 'background-color: #ff0000'
        }
        return colors.get(val, '')
    
    styled_df = display_df[['name', 'symbol', 'Price', 'Market Cap', 'Volume', '24h Change', 
                           'Score', 'risk_level', 'recommendation', 'Potential']].style.map(
        color_recommendation, subset=['recommendation']
    )
    
    st.dataframe(styled_df, use_container_width=True)

def show_complete_analysis(investment_data, timeframe_days):
    """Show complete investment analysis"""
    
    st.header("📊 Complete Investment Analysis")
    
    # Market overview
    sentiment = investment_data['market_sentiment']
    sentiment_emoji = {
        'very_bullish': '🚀',
        'bullish': '📈', 
        'neutral': '➡️',
        'bearish': '📉',
        'very_bearish': '💥'
    }
    
    st.markdown(f"**Market Sentiment:** {sentiment_emoji.get(sentiment, '❓')} {sentiment.replace('_', ' ').title()}")
    
    # Tabs for different analyses
    tab1, tab2, tab3 = st.tabs(["🏆 Top Performers", "🎲 Shitcoins", "📈 Trending"])
    
    with tab1:
        show_top_performers(investment_data['top_performers'], timeframe_days)
    
    with tab2:
        show_shitcoins(investment_data['shitcoins'])
    
    with tab3:
        st.subheader("🔥 Trending Coins")
        trending_df = investment_data['trending']
        
        if not trending_df.empty:
            for i, (_, coin) in enumerate(trending_df.iterrows()):
                st.markdown(f"**#{i+1} {coin['name']} ({coin['symbol']})** - Trending Score: {coin['trending_score']}")
        else:
            st.info("No trending data available.")

def show_market_sentiment(investment_data):
    """Show detailed market sentiment analysis"""
    
    st.header("📊 Market Sentiment Analysis")
    
    sentiment = investment_data['market_sentiment']
    
    # Sentiment display
    sentiment_colors = {
        'very_bullish': '#00ff00',
        'bullish': '#90EE90',
        'neutral': '#FFD700',
        'bearish': '#FFA500', 
        'very_bearish': '#ff0000'
    }
    
    sentiment_descriptions = {
        'very_bullish': 'Extremely positive market conditions. High confidence for investments.',
        'bullish': 'Positive market momentum. Good time for strategic investments.',
        'neutral': 'Stable market conditions. Selective investment opportunities.',
        'bearish': 'Negative market sentiment. Consider defensive strategies.',
        'very_bearish': 'Highly negative conditions. High caution recommended.'
    }
    
    color = sentiment_colors.get(sentiment, '#888888')
    description = sentiment_descriptions.get(sentiment, 'Market sentiment analysis unavailable.')
    
    st.markdown(f"""
    <div style='padding: 20px; border-radius: 10px; background-color: {color}20; border-left: 5px solid {color}'>
        <h3 style='color: {color}; margin: 0;'>Current Sentiment: {sentiment.replace('_', ' ').title()}</h3>
        <p style='margin: 10px 0 0 0;'>{description}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Investment recommendations based on sentiment
    st.subheader("💡 Investment Strategy Recommendations")
    
    if sentiment in ['very_bullish', 'bullish']:
        st.success("""
        **Recommended Strategy: Aggressive Growth**
        - Consider increasing portfolio allocation
        - Look for high-potential shitcoins
        - Take profits on existing positions gradually
        - Set stop-losses to protect gains
        """)
    elif sentiment == 'neutral':
        st.info("""
        **Recommended Strategy: Balanced Approach** 
        - Maintain current positions
        - Dollar-cost average into quality projects
        - Research new opportunities
        - Keep some cash for better entries
        """)
    else:
        st.warning("""
        **Recommended Strategy: Defensive**
        - Reduce risk exposure
        - Focus on established cryptocurrencies
        - Avoid high-risk shitcoins
        - Consider taking profits or setting tight stops
        """)
    
    # Show trending and top performers
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔥 Trending Now")
        trending_df = investment_data['trending']
        if not trending_df.empty:
            st.dataframe(trending_df, use_container_width=True)
        else:
            st.info("No trending data available")
    
    with col2:
        st.subheader("💎 Top Opportunities")
        top_performers = investment_data['top_performers']
        if not top_performers.empty:
            top_3 = top_performers[['name', 'symbol', 'investment_score', 'recommendation']].head(3)
            st.dataframe(top_3, use_container_width=True)
        else:
            st.info("No investment data available")

if __name__ == "__main__":
    show_investment_opportunities()