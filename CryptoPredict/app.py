import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time
import os

# Import custom modules
from utils.crypto_api import CryptoAPI
from utils.technical_analysis import TechnicalAnalysis
from utils.portfolio import Portfolio
from utils.alerts import AlertSystem

# Page configuration
st.set_page_config(
    page_title="Crypto Market Monitor",
    page_icon="₿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Authentication check
from utils.auth import show_auth_interface
from utils.user_portfolio import UserPortfolio
from utils.user_alerts import UserAlertSystem

# Check authentication
current_user = show_auth_interface()
if current_user is None and not getattr(st.session_state, 'demo_mode', False):
    st.stop()

# Initialize user-specific or demo session state
if current_user or getattr(st.session_state, 'demo_mode', False):
    if 'portfolio' not in st.session_state:
        st.session_state.portfolio = UserPortfolio(current_user)
    if 'alerts' not in st.session_state:
        st.session_state.alerts = UserAlertSystem(current_user)
    if 'last_update' not in st.session_state:
        st.session_state.last_update = datetime.now()
    if 'last_auto_investment_check' not in st.session_state:
        st.session_state.last_auto_investment_check = datetime.now()

# Initialize APIs
crypto_api = CryptoAPI()
ta = TechnicalAnalysis()

# Initialize auto-investment system for authenticated users
if current_user or getattr(st.session_state, 'demo_mode', False):
    if 'investment_analyzer' not in st.session_state:
        from utils.investment_analyzer import InvestmentAnalyzer
        st.session_state.investment_analyzer = InvestmentAnalyzer(crypto_api)
    if 'auto_investor' not in st.session_state:
        from utils.auto_investor import AutoInvestor
        st.session_state.auto_investor = AutoInvestor(
            st.session_state.portfolio,
            st.session_state.investment_analyzer,
            crypto_api
        )
    
    # Store crypto_api in session state for rebalancer
    st.session_state.crypto_api = crypto_api

def load_custom_css():
    """Load custom CSS for modern UI"""
    with open('styles.css', 'r') as f:
        css = f.read()
    st.markdown(f'<style>{css}</style>', unsafe_allow_html=True)

def main():
    # Only show main app if user is authenticated or in demo mode
    if not (current_user or getattr(st.session_state, 'demo_mode', False)):
        return
    
    # Load custom styling
    load_custom_css()
    
    # Modern header with gradient background and user info
    demo_badge = " (Demo Mode)" if getattr(st.session_state, 'demo_mode', False) else ""
    user_badge = f" - Welcome {current_user}!" if current_user else ""
    
    st.markdown(f"""
    <div class="main-header fade-in-up">
        <h1 style="margin:0; background: linear-gradient(45deg, #667eea, #764ba2); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 2.5rem; font-weight: 700;">
            🚀 Crypto Market Monitor{demo_badge}
        </h1>
        <p style="margin:0.5rem 0 0 0; color: #6b7280; font-size: 1.1rem;">
            Professional cryptocurrency analysis and automated investment platform{user_badge}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Modern sidebar
    with st.sidebar:
        # Logo and branding
        st.markdown("""
        <div style="text-align: center; padding: 1rem 0 2rem 0;">
            <h2 style="color: white; margin: 0;">₿ CryptoAI</h2>
            <p style="color: #9ca3af; margin: 0.5rem 0 0 0;">Smart Trading Platform</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 🧭 Navigation")
        
        # Modern navigation with icons
        nav_options = {
            "📊 Dashboard": "Dashboard",
            "📈 Technical Analysis": "Technical Analysis", 
            "💼 Portfolio": "Portfolio",
            "🔔 Alerts": "Alerts",
            "💎 Opportunities": "Investment Opportunities",
            "🤖 Auto-Investor": "Auto-Investor",
            "🔗 Exchange Connections": "Exchange Connections",
            "⚖️ Portfolio Rebalancer": "Portfolio Rebalancer",
            "🎬 Trend Animator": "Trend Animator",
            "🎓 Tutorial": "Tutorial",
            "🆘 Help": "Help"
        }
        
        selected_nav = st.selectbox(
            "Choose a page:",
            list(nav_options.keys()),
            label_visibility="collapsed"
        )
        page = nav_options[selected_nav]
        
        # Settings section with modern styling
        st.markdown("### ⚙️ Settings")
        
        # Auto-refresh in a nice container
        st.markdown("""
        <div style="background: rgba(255,255,255,0.1); padding: 1rem; border-radius: 8px; margin: 1rem 0;">
        """, unsafe_allow_html=True)
        auto_refresh = st.checkbox("🔄 Auto-refresh (30s)", value=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Coin selection with better UX
        st.markdown("### 💰 Monitor Coins")
        
        coin_options = {
            "₿ Bitcoin": "bitcoin",
            "Ξ Ethereum": "ethereum", 
            "₳ Cardana": "cardano",
            "◎ Solana": "solana",
            "🔗 Chainlink": "chainlink",
            "● Polkadot": "polkadot",
            "⚡ BNB": "binancecoin",
            "💧 Ripple": "ripple",
            "🐕 Dogecoin": "dogecoin",
            "Ł Litecoin": "litecoin"
        }
        
        selected_display = st.multiselect(
            "Choose coins to monitor:",
            list(coin_options.keys()),
            default=["₿ Bitcoin", "Ξ Ethereum", "₳ Cardana"],
            label_visibility="collapsed"
        )
        selected_coins = [coin_options[coin] for coin in selected_display]
        
        if not selected_coins:
            st.warning("Please select at least one cryptocurrency to monitor.")
            return
    
    # Auto-refresh mechanism
    if auto_refresh:
        placeholder = st.empty()
        if (datetime.now() - st.session_state.last_update).seconds > 30:
            st.session_state.last_update = datetime.now()
            
            # Check for auto-investment opportunities every 5 minutes
            if (datetime.now() - st.session_state.last_auto_investment_check).seconds > 300:
                try:
                    result = st.session_state.auto_investor.auto_invest()
                    if result['status'] == 'completed' and result['investments']:
                        investment_count = len(result['investments'])
                        total_invested = result['total_invested']
                        st.success(f"🤖 Auto-invested ${total_invested:.0f} in {investment_count} opportunities!")
                        
                        # Show details in expander
                        with st.expander("View Auto-Investment Details"):
                            for inv in result['investments']:
                                st.write(f"• {inv['name']} ({inv['symbol'].upper()}): ${inv['amount']:.2f}")
                                st.write(f"  Reason: {inv['reasoning']}")
                                if 'top_platforms' in inv and inv['top_platforms']:
                                    st.write(f"  🏪 Trade on: {', '.join(inv['top_platforms'])}")
                                else:
                                    st.write(f"  🏪 Trade on: Binance, KuCoin, Gate.io")
                    
                    st.session_state.last_auto_investment_check = datetime.now()
                except Exception as e:
                    # Silent fail for automatic checks
                    pass
            
            st.rerun()
    
    # Page routing
    if page == "Dashboard":
        from pages.dashboard_modern import show_modern_dashboard
        show_modern_dashboard(crypto_api, selected_coins)
    elif page == "Technical Analysis":
        from pages.technical_analysis import show_technical_analysis
        show_technical_analysis(crypto_api, ta, selected_coins)
    elif page == "Portfolio":
        from pages.portfolio_modern import show_modern_portfolio
        show_modern_portfolio(crypto_api, st.session_state.portfolio)
    elif page == "Alerts":
        from pages.alerts import show_alerts
        show_alerts(crypto_api, st.session_state.alerts, selected_coins)
    elif page == "Investment Opportunities":
        from pages.investment_opportunities import show_investment_opportunities
        show_investment_opportunities()
    elif page == "Auto-Investor":
        from pages.auto_investor import show_auto_investor
        show_auto_investor()
    elif page == "Tutorial":
        from pages.tutorial import show_tutorial
        show_tutorial()
    elif page == "Exchange Connections":
        from pages.exchange_connections import show_exchange_connections
        show_exchange_connections()
    elif page == "Portfolio Rebalancer":
        from pages.portfolio_rebalancer import show_portfolio_rebalancer
        show_portfolio_rebalancer()
    elif page == "Trend Animator":
        from pages.trend_animator import show_trend_animator
        show_trend_animator()
    elif page == "Help":
        from pages.help_center import show_help_center
        show_help_center()

if __name__ == "__main__":
    main()
