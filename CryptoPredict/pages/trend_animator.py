import streamlit as st
import plotly.graph_objects as go
from utils.trend_animator import PersonalizedTrendAnimator
from utils.crypto_api import CryptoAPI
from utils.user_portfolio import UserPortfolio
from utils.investment_analyzer import InvestmentAnalyzer
from utils.auth import AuthManager
import time

def show_trend_animator():
    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 2rem; border-radius: 20px; margin-bottom: 2rem;">
        <h1 style="color: white; text-align: center; margin: 0; font-size: 2.5rem;">
            🎬 Personalized Investment Trend Animator
        </h1>
        <p style="color: white; text-align: center; margin: 0.5rem 0 0 0; font-size: 1.2rem; opacity: 0.9;">
            Watch your investments come alive with dynamic visualizations
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check authentication
    auth_manager = AuthManager()
    if 'user_authenticated' not in st.session_state or not st.session_state.user_authenticated:
        st.warning("🔐 Please log in to view your personalized trend animations")
        return
    
    username = st.session_state.get('username')
    is_demo = st.session_state.get('demo_mode', False)
    
    # Initialize components
    crypto_api = CryptoAPI()
    portfolio = UserPortfolio(username)
    investment_analyzer = InvestmentAnalyzer(crypto_api)
    trend_animator = PersonalizedTrendAnimator(crypto_api, portfolio, investment_analyzer)
    
    # Create tabs for different animations
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Portfolio Growth", 
        "🎯 Opportunity Map", 
        "🏁 Performance Race", 
        "🥧 Allocation Trends",
        "📊 Trend Summary"
    ])
    
    with tab1:
        st.subheader("📈 Portfolio Growth Animation")
        st.write("Watch how your portfolio value has evolved over time")
        
        col1, col2 = st.columns([3, 1])
        
        with col2:
            days_back = st.slider("Days to animate", 7, 90, 30, key="growth_days")
            
            if st.button("🎬 Generate Growth Animation", key="growth_btn"):
                with st.spinner("Creating your portfolio growth animation..."):
                    fig = trend_animator.create_portfolio_growth_animation(days_back)
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Show trend metrics
                    metrics = trend_animator.create_trend_summary_metrics()
                    
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        st.metric(
                            "Portfolio Value", 
                            f"${metrics['total_value']:,.2f}",
                            f"{metrics['total_return']:+.2f}%"
                        )
                    with col_b:
                        st.metric(
                            "Total Positions", 
                            metrics['total_positions'],
                            f"Manual: {metrics['manual_positions']}, AI: {metrics['ai_positions']}"
                        )
                    with col_c:
                        st.metric(
                            "Avg Performance", 
                            f"{metrics['avg_performance']:+.2f}%",
                            "Per position"
                        )
        
        with col1:
            st.info("""
            **💡 How to read this animation:**
            - **Green line**: Your total portfolio value
            - **Red line**: Your manual investment picks
            - **Teal line**: AI-recommended investments
            - Click the play button to see your growth journey unfold!
            """)
    
    with tab2:
        st.subheader("🎯 Investment Opportunity Map")
        st.write("Explore current investment opportunities based on your preferences")
        
        col1, col2 = st.columns([3, 1])
        
        with col2:
            st.markdown("**Filter Options:**")
            min_score = st.slider("Minimum Investment Score", 1.0, 10.0, 5.0, 0.5, key="opp_score")
            include_shitcoins = st.checkbox("Include high-potential small caps", True, key="opp_shitcoins")
            
            if st.button("🎯 Generate Opportunity Map", key="opp_btn"):
                with st.spinner("Analyzing investment opportunities..."):
                    fig = trend_animator.create_opportunity_bubble_animation()
                    st.plotly_chart(fig, use_container_width=True)
        
        with col1:
            st.info("""
            **💡 How to read this map:**
            - **X-axis**: Investment score (higher = better opportunity)
            - **Y-axis**: 24-hour price change
            - **Bubble size**: Market capitalization
            - **Colors**: Green for established coins, Red for high-potential picks
            - **Quadrants**: Top-right is ideal (high score + gains)
            """)
    
    with tab3:
        st.subheader("🏁 Performance Race")
        st.write("Watch your coins compete in real-time performance")
        
        col1, col2 = st.columns([3, 1])
        
        with col2:
            st.markdown("**Race Settings:**")
            race_period = st.selectbox("Race Period", ["7 days", "30 days", "90 days"], key="race_period")
            auto_play = st.checkbox("Auto-play animation", True, key="race_auto")
            
            if st.button("🏁 Start the Race", key="race_btn"):
                with st.spinner("Setting up the performance race..."):
                    fig = trend_animator.create_performance_race_animation()
                    st.plotly_chart(fig, use_container_width=True)
        
        with col1:
            st.info("""
            **💡 Race Rules:**
            - Each bar represents one of your coins
            - Length shows performance percentage
            - Red bars are your manual picks
            - Teal bars are AI recommendations
            - Watch the animation to see which coins are winning!
            """)
    
    with tab4:
        st.subheader("🥧 Portfolio Allocation Trends")
        st.write("Visualize how your portfolio allocation has changed")
        
        col1, col2 = st.columns([3, 1])
        
        with col2:
            st.markdown("**Allocation View:**")
            show_small_positions = st.checkbox("Show positions < 5%", False, key="alloc_small")
            
            if st.button("🥧 Generate Allocation Chart", key="alloc_btn"):
                with st.spinner("Creating allocation visualization..."):
                    fig = trend_animator.create_allocation_pie_animation()
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Show allocation breakdown
                    manual_positions = portfolio.get_manual_positions()
                    ai_positions = portfolio.get_ai_positions()
                    positions = manual_positions + ai_positions
                    if positions:
                        st.markdown("**Detailed Breakdown:**")
                        for pos in positions[:5]:  # Top 5 positions
                            percentage = (pos['current_value'] / portfolio.get_portfolio_summary()['total_value']) * 100
                            st.write(f"• **{pos['symbol']}**: {percentage:.1f}% (${pos['current_value']:,.2f})")
        
        with col1:
            st.info("""
            **💡 Understanding your allocation:**
            - Each slice represents a position in your portfolio
            - Slice size is proportional to value
            - Colors help distinguish between different coins
            - Gray slice represents available cash
            - Hover for detailed information
            """)
    
    with tab5:
        st.subheader("📊 Comprehensive Trend Summary")
        st.write("Key insights from your investment trends")
        
        # Get trend metrics
        metrics = trend_animator.create_trend_summary_metrics()
        
        # Display key metrics in cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%); padding: 1.5rem; border-radius: 15px; text-align: center;">
                <h3 style="color: white; margin: 0;">Portfolio Value</h3>
                <h2 style="color: white; margin: 0.5rem 0 0 0;">${:,.2f}</h2>
                <p style="color: white; margin: 0; opacity: 0.8;">Total Return: {:+.2f}%</p>
            </div>
            """.format(metrics['total_value'], metrics['total_return']), unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); padding: 1.5rem; border-radius: 15px; text-align: center;">
                <h3 style="color: #2C3E50; margin: 0;">Active Positions</h3>
                <h2 style="color: #2C3E50; margin: 0.5rem 0 0 0;">{}</h2>
                <p style="color: #2C3E50; margin: 0; opacity: 0.8;">Manual: {} | AI: {}</p>
            </div>
            """.format(metrics['total_positions'], metrics['manual_positions'], metrics['ai_positions']), unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%); padding: 1.5rem; border-radius: 15px; text-align: center;">
                <h3 style="color: #2C3E50; margin: 0;">Avg Performance</h3>
                <h2 style="color: #2C3E50; margin: 0.5rem 0 0 0;">{:+.2f}%</h2>
                <p style="color: #2C3E50; margin: 0; opacity: 0.8;">Per position</p>
            </div>
            """.format(metrics['avg_performance']), unsafe_allow_html=True)
        
        with col4:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); padding: 1.5rem; border-radius: 15px; text-align: center;">
                <h3 style="color: #2C3E50; margin: 0;">Cash Allocation</h3>
                <h2 style="color: #2C3E50; margin: 0.5rem 0 0 0;">{:.1f}%</h2>
                <p style="color: #2C3E50; margin: 0; opacity: 0.8;">Available to invest</p>
            </div>
            """.format(metrics['cash_percentage']), unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Performance highlights
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🌟 Top Performer")
            if metrics['best_performer']:
                best = metrics['best_performer']
                st.success(f"""
                **{best['symbol']}**
                - Return: {best.get('total_return_percentage', 0):+.2f}%
                - Value: ${best['current_value']:,.2f}
                - Type: {best.get('portfolio_type', 'manual').title()}
                """)
            else:
                st.info("No positions to analyze yet")
        
        with col2:
            st.markdown("### 📉 Needs Attention")
            if metrics['worst_performer']:
                worst = metrics['worst_performer']
                if worst.get('total_return_percentage', 0) < -5:
                    st.warning(f"""
                    **{worst['symbol']}**
                    - Return: {worst.get('total_return_percentage', 0):+.2f}%
                    - Value: ${worst['current_value']:,.2f}
                    - Consider reviewing this position
                    """)
                else:
                    st.info("All positions performing within normal range")
            else:
                st.info("No positions to analyze yet")
        
        # Trend insights
        st.markdown("### 💡 Personalized Insights")
        
        insights = []
        
        if metrics['ai_positions'] > metrics['manual_positions']:
            insights.append("🤖 You're relying more on AI recommendations - great for diversification!")
        elif metrics['manual_positions'] > metrics['ai_positions']:
            insights.append("👤 You prefer manual picks - shows confidence in your research!")
        
        if metrics['cash_percentage'] > 20:
            insights.append("💰 High cash allocation - consider investing in promising opportunities")
        elif metrics['cash_percentage'] < 5:
            insights.append("⚡ Low cash reserves - you're fully invested! Consider keeping some cash for opportunities")
        
        if metrics['avg_performance'] > 5:
            insights.append("🚀 Excellent average performance - you're beating the market!")
        elif metrics['avg_performance'] < -5:
            insights.append("📈 Portfolio in a dip - could be a great time to buy more of your favorites")
        
        if insights:
            for insight in insights:
                st.info(insight)
        else:
            st.info("📊 Keep investing regularly to see more personalized insights!")
    
    # Add refresh controls
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        if st.button("🔄 Refresh All Data", key="refresh_all"):
            st.cache_data.clear()
            st.rerun()

if __name__ == "__main__":
    show_trend_animator()