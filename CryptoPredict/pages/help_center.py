import streamlit as st

def show_help_center():
    """Display help center with FAQs and troubleshooting"""
    
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(59, 130, 246, 0.15) 100%);
        border-radius: 20px;
        padding: 2rem;
        margin: 2rem 0;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.2);
        backdrop-filter: blur(10px);
    ">
        <h1 style="margin: 0 0 1rem 0; color: #1f2937; font-weight: 700; font-size: 2.5rem;">
            🆘 Help Center
        </h1>
        <p style="margin: 0; color: #6b7280; font-size: 1.2rem;">
            Find answers to common questions and troubleshooting tips
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # FAQ Sections
    faq_sections = ["General Questions", "Portfolio & Trading", "Auto-Investor", "Technical Issues", "Mobile App"]
    
    selected_faq = st.selectbox("Choose a help topic:", faq_sections)
    
    if selected_faq == "General Questions":
        show_general_faq()
    elif selected_faq == "Portfolio & Trading":
        show_portfolio_faq()
    elif selected_faq == "Auto-Investor":
        show_auto_investor_faq()
    elif selected_faq == "Technical Issues":
        show_technical_faq()
    elif selected_faq == "Mobile App":
        show_mobile_faq()

def create_faq_item(question, answer):
    """Create an FAQ item with expandable answer"""
    with st.expander(f"❓ {question}"):
        st.markdown(answer)

def show_general_faq():
    """Show general FAQ items"""
    st.markdown("## 🏠 General Questions")
    
    create_faq_item(
        "Is this real money trading?",
        """
        No, this is a **paper trading** application that uses virtual money. You start with $10,000 in virtual cash to practice trading strategies without any financial risk.
        
        This is perfect for:
        - Learning how cryptocurrency markets work
        - Testing investment strategies
        - Understanding the platform before real trading
        """
    )
    
    create_faq_item(
        "What cryptocurrencies can I monitor?",
        """
        The app currently supports monitoring of major cryptocurrencies including:
        - Bitcoin (BTC)
        - Ethereum (ETH) 
        - Cardano (ADA)
        - Solana (SOL)
        - Chainlink (LINK)
        - Polkadot (DOT)
        - Binance Coin (BNB)
        - Ripple (XRP)
        - Dogecoin (DOGE)
        - Litecoin (LTC)
        
        You can select which ones to monitor from the sidebar.
        """
    )
    
    create_faq_item(
        "How often is the data updated?",
        """
        - **Market Data**: Updated every 30 seconds when auto-refresh is enabled
        - **Prices**: Real-time data from CoinGecko API
        - **Auto-Investor**: Scans for opportunities every 5 minutes
        - **Technical Analysis**: Calculated in real-time based on latest price data
        """
    )

def show_portfolio_faq():
    """Show portfolio and trading FAQ"""
    st.markdown("## 💼 Portfolio & Trading")
    
    create_faq_item(
        "What's the difference between Manual and AI portfolios?",
        """
        **My Manual Picks**:
        - Coins you research and select yourself
        - You control all buy/sell decisions
        - Build your own watchlist
        - Execute trades when you want
        
        **AI Recommendations**:
        - Coins selected by AI analysis
        - Automated investment execution
        - Algorithm-based opportunity identification
        - Hands-off investment approach
        
        Both portfolios are tracked separately so you can compare performance.
        """
    )
    
    create_faq_item(
        "How do I execute a trade?",
        """
        1. Go to the Portfolio page
        2. Fill in the trade form:
           - Select Buy or Sell
           - Enter coin symbol (e.g., BTC)
           - Set quantity and price
           - Choose portfolio type (for buys)
        3. Review the order summary
        4. Click "Execute Order"
        
        Make sure you have sufficient virtual cash for buy orders!
        """
    )
    
    create_faq_item(
        "Can I sell partial positions?",
        """
        Yes! Each position card has quick action buttons:
        - **Sell 25%**: Sell a quarter of your position
        - **Sell 50%**: Sell half of your position  
        - **Sell 75%**: Sell three quarters
        - **Sell All**: Sell the entire position
        
        This helps with position management and taking profits gradually.
        """
    )

def show_auto_investor_faq():
    """Show auto-investor FAQ"""
    st.markdown("## 🤖 Auto-Investor")
    
    create_faq_item(
        "How does the AI pick investments?",
        """
        The AI analyzes 15+ factors for each cryptocurrency:
        
        **Price Analysis**:
        - Recent price trends and momentum
        - Support and resistance levels
        - Volatility patterns
        
        **Volume Analysis**:
        - Trading volume trends
        - Liquidity assessment
        - Market activity patterns
        
        **Market Analysis**:
        - Market capitalization
        - Relative performance vs market
        - Historical patterns
        
        Each coin gets a score from 0-10, and only the highest-scoring opportunities are selected for investment.
        """
    )
    
    create_faq_item(
        "How often does auto-investing happen?",
        """
        - **Scanning**: Every 5 minutes for new opportunities
        - **Investing**: Only when high-quality opportunities are found
        - **Cooldown**: 5-minute minimum between investments
        - **Limits**: Maximum number of positions to prevent over-concentration
        
        The system is designed to be patient and only invest when conditions are favorable.
        """
    )
    
    create_faq_item(
        "Can I control the investment amounts?",
        """
        Yes! You have full control over investment amounts:
        
        **Sliders**:
        - Established coins: $100 - $10,000
        - Small cap coins: $50 - $5,000
        
        **Presets**:
        - 💼 Balanced: Conservative amounts
        - 🚀 Aggressive: Higher amounts  
        - 🎲 High Roller: Maximum amounts
        
        The AI will never exceed your specified limits.
        """
    )

def show_technical_faq():
    """Show technical issues FAQ"""
    st.markdown("## 🔧 Technical Issues")
    
    create_faq_item(
        "The app shows 'API request failed' errors",
        """
        This happens when the CoinGecko API rate limit is reached (50 requests/minute on free tier).
        
        **Solutions**:
        - Wait a few minutes for the rate limit to reset
        - Reduce the number of monitored cryptocurrencies
        - Disable auto-refresh temporarily
        - The app will continue working once the limit resets
        
        This is normal with the free API tier and doesn't affect functionality long-term.
        """
    )
    
    create_faq_item(
        "Charts are not loading",
        """
        **Possible causes**:
        - Internet connection issues
        - CoinGecko API rate limits
        - Browser cache issues
        
        **Solutions**:
        1. Refresh the page (Ctrl+R or Cmd+R)
        2. Check your internet connection
        3. Wait a few minutes and try again
        4. Clear browser cache and cookies
        5. Try a different browser
        """
    )
    
    create_faq_item(
        "My trades are not executing",
        """
        **Check these common issues**:
        - Do you have sufficient virtual cash?
        - Is the coin symbol correct? (use BTC, not Bitcoin)
        - Are quantity and price filled in correctly?
        - Try refreshing the page and trying again
        
        **For sell orders**:
        - Make sure you own the cryptocurrency you're trying to sell
        - Check that you have enough quantity to sell
        """
    )

def show_mobile_faq():
    """Show mobile app FAQ"""
    st.markdown("## 📱 Mobile App")
    
    create_faq_item(
        "How do I download the mobile app?",
        """
        The mobile app is available as an Android APK:
        
        1. Go to the project files and find `MOBILE_SETUP_GUIDE.md`
        2. Follow the build instructions to create the APK
        3. Install the APK on your Android device
        4. The app will sync with your web portfolio data
        
        **Note**: The mobile app uses the same virtual trading system as the web version.
        """
    )
    
    create_faq_item(
        "Mobile app features vs web version",
        """
        **Mobile App Features**:
        - Touch-optimized interface
        - Bottom navigation for thumb access
        - Swipe gestures and horizontal scrolling
        - One-tap auto-investment
        - Real-time notifications
        - Offline viewing of last loaded data
        
        **Web Version Features**:
        - Full technical analysis tools
        - Detailed charts and indicators
        - Complete tutorial system
        - Advanced portfolio management
        - Comprehensive settings
        
        Both versions share the same core functionality and data.
        """
    )
    
    create_faq_item(
        "Mobile app not connecting to data",
        """
        **Troubleshooting steps**:
        1. Check your internet connection
        2. Make sure you're using the latest APK version
        3. Try closing and reopening the app
        4. Check if the web version is working
        5. Clear app data and restart
        
        The mobile app uses the same API as the web version, so connection issues usually affect both platforms.
        """
    )

# Contact and support section
def show_support_section():
    """Show support and contact information"""
    st.markdown("---")
    st.markdown("### 📞 Still Need Help?")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **📚 Learning Resources**
        - Complete the Tutorial section first
        - Try the Quick Start Guide
        - Practice with small amounts
        - Read the Best Practices guide
        """)
    
    with col2:
        st.markdown("""
        **🔧 Technical Support**
        - Check Technical Issues FAQ above
        - Refresh the page and try again
        - Ensure stable internet connection
        - Try using a different browser
        """)
    
    st.info("💡 **Tip**: Most issues can be resolved by refreshing the page or waiting for API rate limits to reset.")