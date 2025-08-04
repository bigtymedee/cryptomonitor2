import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime, timedelta

def create_tutorial_card(title, content, icon="📚", color="#3b82f6"):
    """Create a tutorial step card"""
    return f"""
    <div style="
        background: rgba(255, 255, 255, 0.95);
        border-left: 4px solid {color};
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        backdrop-filter: blur(10px);
    ">
        <div style="display: flex; align-items: center; margin-bottom: 1rem;">
            <span style="font-size: 1.5rem; margin-right: 0.5rem;">{icon}</span>
            <h3 style="margin: 0; color: #1f2937; font-weight: 600;">{title}</h3>
        </div>
        <div style="color: #374151; line-height: 1.6;">
            {content}
        </div>
    </div>
    """

def show_tutorial():
    """Display comprehensive tutorial for new users"""
    
    # Hero section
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
            🎓 Complete Tutorial Guide
        </h1>
        <p style="margin: 0; color: #6b7280; font-size: 1.2rem;">
            Step-by-step instructions for beginners and advanced users
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Important notice for new users
    st.info("👋 **New to cryptocurrency?** This tutorial explains everything step-by-step, even if you've never invested before. Take your time and follow along at your own pace!")
    
    # Quick navigation
    st.markdown("### 🧭 Quick Navigation")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("👋 Getting Started", use_container_width=True):
            st.session_state.tutorial_section = "getting_started"
    
    with col2:
        if st.button("💼 Portfolio Management", use_container_width=True):
            st.session_state.tutorial_section = "portfolio"
    
    with col3:
        if st.button("📊 Analysis Tools", use_container_width=True):
            st.session_state.tutorial_section = "analysis"
    
    with col4:
        if st.button("🔗 Exchange Setup", use_container_width=True):
            st.session_state.tutorial_section = "exchanges"
    
    # Get current tutorial section from session state
    current_section = st.session_state.get('tutorial_section', 'overview')
    
    st.markdown("---")
    
    # Show content based on selected section
    if current_section == "getting_started":
        show_getting_started_detailed()
    elif current_section == "portfolio":
        show_portfolio_management_detailed()
    elif current_section == "analysis":
        show_analysis_tools_detailed()
    elif current_section == "exchanges":
        show_exchange_setup_detailed()
    elif current_section == "auto_investor":
        show_auto_investor_detailed()
    elif current_section == "rebalancing":
        show_rebalancing_detailed()
    elif current_section == "alerts":
        show_alerts_detailed()
    elif current_section == "mobile":
        show_mobile_app_detailed()
    else:
        # Default overview
        show_tutorial_overview()

def show_tutorial_overview():
    """Show tutorial overview with all available sections"""
    
    st.markdown("### 📚 Tutorial Sections")
    st.markdown("Choose any section below to learn about specific features:")
    
    # Tutorial section cards
    tutorial_sections = [
        {
            "title": "👋 Getting Started (Beginners)",
            "description": "Learn the basics: What is cryptocurrency, how to create an account, and your first steps",
            "icon": "👋",
            "color": "#10b981",
            "action": "getting_started"
        },
        {
            "title": "💼 Portfolio Management",
            "description": "How to track your investments, buy/sell crypto, and manage your portfolio",
            "icon": "💼", 
            "color": "#3b82f6",
            "action": "portfolio"
        },
        {
            "title": "📊 Analysis & Charts",
            "description": "Understanding market trends, reading charts, and using technical analysis tools",
            "icon": "📊",
            "color": "#8b5cf6",
            "action": "analysis"
        },
        {
            "title": "🔗 Exchange Connections",
            "description": "Connect real exchange accounts like Coinbase and Crypto.com for live trading",
            "icon": "🔗",
            "color": "#f59e0b",
            "action": "exchanges"
        },
        {
            "title": "🤖 Auto-Investor Setup",
            "description": "Set up automated investing to buy promising cryptocurrencies automatically",
            "icon": "🤖",
            "color": "#ef4444",
            "action": "auto_investor"
        },
        {
            "title": "⚖️ Portfolio Rebalancing",
            "description": "Keep your portfolio balanced with professional investment strategies",
            "icon": "⚖️",
            "color": "#06b6d4",
            "action": "rebalancing"
        },
        {
            "title": "🔔 Alerts & Notifications",
            "description": "Get notified when prices hit your targets or when opportunities arise",
            "icon": "🔔",
            "color": "#84cc16",
            "action": "alerts"
        },
        {
            "title": "📱 Mobile App Guide",
            "description": "Download and use the mobile APK version on your Android phone",
            "icon": "📱",
            "color": "#f97316",
            "action": "mobile"
        }
    ]
    
    # Display tutorial cards
    for i in range(0, len(tutorial_sections), 2):
        col1, col2 = st.columns(2)
        
        with col1:
            section = tutorial_sections[i]
            st.markdown(f"""
            <div style="
                background: rgba(255, 255, 255, 0.95);
                border-left: 4px solid {section['color']};
                border-radius: 12px;
                padding: 1.5rem;
                margin: 1rem 0;
                box-shadow: 0 4px 15px rgba(0,0,0,0.1);
                cursor: pointer;
            ">
                <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                    <span style="font-size: 1.5rem; margin-right: 0.5rem;">{section['icon']}</span>
                    <h3 style="margin: 0; color: #1f2937; font-weight: 600;">{section['title']}</h3>
                </div>
                <p style="color: #6b7280; margin: 0; line-height: 1.5;">
                    {section['description']}
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button(f"Start {section['title']}", key=f"btn_{section['action']}", use_container_width=True):
                st.session_state.tutorial_section = section['action']
                st.rerun()
        
        if i + 1 < len(tutorial_sections):
            with col2:
                section = tutorial_sections[i + 1]
                st.markdown(f"""
                <div style="
                    background: rgba(255, 255, 255, 0.95);
                    border-left: 4px solid {section['color']};
                    border-radius: 12px;
                    padding: 1.5rem;
                    margin: 1rem 0;
                    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
                    cursor: pointer;
                ">
                    <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                        <span style="font-size: 1.5rem; margin-right: 0.5rem;">{section['icon']}</span>
                        <h3 style="margin: 0; color: #1f2937; font-weight: 600;">{section['title']}</h3>
                    </div>
                    <p style="color: #6b7280; margin: 0; line-height: 1.5;">
                        {section['description']}
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"Start {section['title']}", key=f"btn_{section['action']}", use_container_width=True):
                    st.session_state.tutorial_section = section['action']
                    st.rerun()

def show_getting_started_detailed():
    """Extremely detailed getting started guide for complete beginners"""
    
    # Back button
    if st.button("← Back to Tutorial Overview"):
        st.session_state.tutorial_section = "overview"
        st.rerun()
    
    st.markdown("# 👋 Getting Started - Complete Beginner's Guide")
    
    st.markdown("""
    <div style="background: #fef3c7; border-left: 4px solid #f59e0b; padding: 1rem; border-radius: 8px; margin: 1rem 0;">
        <h4 style="margin: 0 0 0.5rem 0; color: #92400e;">📚 What You'll Learn</h4>
        <p style="margin: 0; color: #92400e;">
            • What cryptocurrency is and why people invest in it<br>
            • How to create your account and keep it secure<br>
            • Understanding the main features of this app<br>
            • Making your first practice investment
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Step-by-step sections
    with st.expander("💡 What is Cryptocurrency? (Click to expand)", expanded=True):
        st.markdown("""
        ### Simple Explanation
        
        **Cryptocurrency** is digital money that exists only on computers and the internet. Think of it like this:
        
        - **Regular money**: Physical bills and coins you can hold
        - **Cryptocurrency**: Digital coins that exist only on computers
        
        ### Popular Cryptocurrencies
        
        1. **Bitcoin (BTC)** - The first and most famous cryptocurrency, like "digital gold"
        2. **Ethereum (ETH)** - Used for "smart contracts" and digital applications
        3. **Cardano (ADA)** - Focused on being environmentally friendly
        4. **Solana (SOL)** - Known for being very fast
        
        ### Why Do People Invest?
        
        - **Potential Growth**: Some cryptocurrencies have increased in value significantly
        - **Future Technology**: Many believe crypto will be widely used in the future
        - **Portfolio Diversification**: Adding crypto to traditional investments
        
        ⚠️ **Important**: Cryptocurrency is risky. Prices can go up or down quickly. Never invest more than you can afford to lose.
        """)
    
    with st.expander("🔐 Creating Your Account", expanded=False):
        st.markdown("""
        ### Step 1: Choose Your Account Type
        
        You have two options:
        
        **Option A: Demo Mode (Recommended for Beginners)**
        - Practice with fake money
        - Learn without any risk
        - Perfect for understanding how everything works
        - No personal information required
        
        **Option B: Create Full Account**
        - Save your real investment data
        - Connect to real exchanges (advanced)
        - Track your actual portfolio
        
        ### Step 2: Registration Process
        
        If you choose to create a full account:
        
        1. **Click "Create Account" in the sidebar**
        2. **Choose a username**: Pick something you'll remember
        3. **Create a strong password**: 
           - At least 8 characters
           - Mix of letters, numbers, and symbols
           - Don't use the same password as other websites
        4. **Confirm your password**: Type it again to make sure it's correct
        5. **Click "Register"**
        
        ### Step 3: First Login
        
        1. Enter your username and password
        2. Click "Sign In"
        3. You're now logged in and your data will be saved!
        
        💡 **Tip**: Write down your username and password in a safe place. We cannot recover forgotten passwords.
        """)
    
    with st.expander("🏠 Understanding the Main Dashboard", expanded=False):
        st.markdown("""
        ### What You'll See on the Dashboard
        
        When you first open the app, you'll see the **Dashboard** page. Here's what everything means:
        
        #### 1. Market Overview Cards (Top Section)
        - **Bitcoin Price**: Current price of Bitcoin in US dollars
        - **Ethereum Price**: Current price of Ethereum
        - **Market Cap**: Total value of all cryptocurrencies combined
        - **24h Change**: How much prices changed in the last day
        
        #### 2. Price Charts (Middle Section)
        - **Line graphs** showing how prices changed over time
        - **Green lines** = prices went up
        - **Red lines** = prices went down
        - **Time periods**: You can view 1 day, 1 week, 1 month, etc.
        
        #### 3. Top Cryptocurrencies Table (Bottom Section)
        - **Rank**: How popular/valuable each cryptocurrency is
        - **Name**: The name of the cryptocurrency
        - **Price**: Current price in US dollars
        - **Change**: How much it went up or down recently
        - **Market Cap**: Total value of all coins of that type
        
        ### Navigation Menu (Left Side)
        
        - **📊 Dashboard**: Main overview page (you're here!)
        - **📈 Technical Analysis**: Advanced charts and indicators
        - **💼 Portfolio**: Track your investments
        - **🔔 Alerts**: Get notified about price changes
        - **💎 Opportunities**: Find good investment opportunities
        - **🤖 Auto-Investor**: Automatically invest for you
        - **🔗 Exchange Connections**: Connect real trading accounts
        - **⚖️ Portfolio Rebalancer**: Keep your investments balanced
        - **🎓 Tutorial**: This tutorial section
        - **🆘 Help**: Get help and support
        """)
    
    with st.expander("💰 Your First Practice Investment", expanded=False):
        st.markdown("""
        ### Understanding Virtual Money
        
        When you start, you get **$10,000 in virtual money** to practice with. This is not real money - it's for learning!
        
        ### Step 1: Go to Portfolio Page
        1. Click **"💼 Portfolio"** in the left menu
        2. You'll see your virtual cash balance: $10,000.00
        
        ### Step 2: Make Your First Purchase
        
        Let's buy some Bitcoin as practice:
        
        1. **Find the "Buy Cryptocurrency" section**
        2. **Select Bitcoin (BTC)** from the dropdown menu
        3. **Enter amount**: Start with $100 (just for practice)
        4. **Click "Buy"**
        
        Congratulations! You just made your first practice investment.
        
        ### Step 3: Understanding What Happened
        
        After buying:
        - Your **cash balance** decreased by $100
        - You now **own some Bitcoin**
        - The **amount of Bitcoin** you own depends on the current price
        - You can see your Bitcoin in the "Portfolio Positions" section
        
        ### Step 4: Watch Your Investment
        
        - Bitcoin's price changes throughout the day
        - If the price goes up, your investment is worth more
        - If the price goes down, your investment is worth less
        - The "Portfolio Value" shows your total investment worth
        
        ### Step 5: Practice Selling (Optional)
        
        To sell your Bitcoin:
        1. Find your Bitcoin in "Portfolio Positions"
        2. Click the "Sell" button
        3. Choose how much to sell (you can sell part or all)
        4. Click "Confirm Sale"
        
        The money from the sale goes back to your cash balance.
        """)
    
    with st.expander("🛡️ Safety and Best Practices", expanded=False):
        st.markdown("""
        ### Important Safety Rules
        
        #### 1. Start Small and Learn
        - Use demo mode first to practice
        - When ready for real money, start with small amounts
        - Only invest what you can afford to lose completely
        
        #### 2. Do Your Research
        - Learn about cryptocurrencies before investing
        - Understand that prices can be very volatile (change quickly)
        - Don't invest based on social media hype
        
        #### 3. Account Security
        - Use a strong, unique password
        - Never share your login information
        - Log out when using shared computers
        
        #### 4. Diversification
        - Don't put all money in one cryptocurrency
        - Consider spreading investments across multiple coins
        - The app can help you with this using the Portfolio Rebalancer
        
        #### 5. Regular Monitoring
        - Check your investments regularly but don't panic over daily changes
        - Use the Alerts feature to stay informed
        - Remember: cryptocurrency markets never close (24/7)
        
        ### Red Flags to Avoid
        
        ❌ **Never**: 
        - Invest borrowed money
        - Invest rent/food money
        - Make decisions based on fear or greed
        - Follow "get rich quick" schemes
        
        ✅ **Always**:
        - Invest only extra money
        - Have a long-term plan
        - Keep learning and staying informed
        - Use tools like this app to help make informed decisions
        """)
    
    with st.expander("🎯 Next Steps", expanded=False):
        st.markdown("""
        ### Now That You Know the Basics
        
        Here's what to do next:
        
        #### 1. Explore the Dashboard (5 minutes)
        - Look at different cryptocurrency prices
        - Try changing the chart time periods
        - Get familiar with the interface
        
        #### 2. Practice with Portfolio (10 minutes)
        - Make a few practice investments
        - Try buying different cryptocurrencies
        - Practice selling and see how it works
        
        #### 3. Learn About Technical Analysis (When Ready)
        - Click "📊 Analysis Tools" in this tutorial
        - Learn to read charts and patterns
        - Understand market indicators
        
        #### 4. Set Up Alerts (Helpful Feature)
        - Go to "🔔 Alerts" page
        - Set price alerts for cryptocurrencies you're interested in
        - Get notified when prices reach certain levels
        
        #### 5. Try Auto-Investor (Advanced)
        - When comfortable, explore the Auto-Investor feature
        - It can help find and invest in promising opportunities
        - Always start with small amounts
        
        ### Getting Help
        
        - Use the **🆘 Help** section for common questions
        - All features have helpful tooltips (hover over ? icons)
        - Take your time - there's no rush to use advanced features
        
        ### Remember
        This is a learning journey. Take your time, practice with virtual money first, and gradually learn more advanced features as you become comfortable.
        """)
    
    # Quick action buttons
    st.markdown("---")
    st.markdown("### 🚀 Ready for Next Steps?")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("💼 Learn Portfolio Management", use_container_width=True):
            st.session_state.tutorial_section = "portfolio"
            st.rerun()
    
    with col2:
        if st.button("📊 Explore Analysis Tools", use_container_width=True):
            st.session_state.tutorial_section = "analysis"
            st.rerun()
    
    with col3:
        if st.button("🔔 Set Up Alerts", use_container_width=True):
            st.session_state.tutorial_section = "alerts"
            st.rerun()

def show_portfolio_management_detailed():
    """Detailed portfolio management tutorial"""
    
    # Back button
    if st.button("← Back to Tutorial Overview"):
        st.session_state.tutorial_section = "overview"
        st.rerun()
    
    st.markdown("# 💼 Portfolio Management - Complete Guide")
    
    st.info("📚 This section teaches you everything about managing your cryptocurrency investments, from basic buying and selling to advanced portfolio strategies.")
    
    with st.expander("🏦 Understanding Your Portfolio", expanded=True):
        st.markdown("""
        ### What is a Portfolio?
        
        Your **portfolio** is like your investment account. It shows:
        - How much money you have available (cash balance)
        - What cryptocurrencies you own
        - How much each investment is worth
        - Your total portfolio value
        
        ### Two Portfolio Types in This App
        
        #### 1. My Manual Picks (You Control)
        - **You decide** what to buy and sell
        - **Full control** over every investment decision
        - **Good for**: Learning and specific investments you want to make
        
        #### 2. AI Recommendations (Automated)
        - **AI decides** what to buy based on market analysis
        - **Automatic execution** of promising opportunities
        - **Good for**: Hands-off investing and discovering new opportunities
        
        ### Key Portfolio Metrics
        
        - **Total Value**: Worth of all your investments combined
        - **Cash Balance**: Money available to make new investments
        - **Total Return**: How much money you've made or lost
        - **Percentage Change**: Your return as a percentage
        """)
    
    with st.expander("🛒 How to Buy Cryptocurrency", expanded=False):
        st.markdown("""
        ### Step-by-Step Buying Process
        
        #### Step 1: Navigate to Portfolio
        1. Click **"💼 Portfolio"** in the left sidebar
        2. You'll see your current portfolio overview
        
        #### Step 2: Find the Buy Section
        1. Look for **"Buy Cryptocurrency"** section
        2. This is usually in the middle or bottom of the page
        
        #### Step 3: Choose What to Buy
        1. **Click the dropdown menu** that says "Select cryptocurrency"
        2. **Choose a cryptocurrency** from the list:
           - Bitcoin (BTC) - Most popular and stable
           - Ethereum (ETH) - Second largest, good for beginners
           - Cardano (ADA) - Environmentally friendly option
           - And many more options...
        
        #### Step 4: Decide How Much to Spend
        1. **Enter the dollar amount** you want to spend
        2. **Start small** - maybe $50-100 for your first investment
        3. **Make sure you have enough cash** - check your cash balance at the top
        
        #### Step 5: Review and Confirm
        1. **Double-check** your selection and amount
        2. **Click "Buy"** button
        3. **Confirm the purchase** when prompted
        
        #### What Happens After You Buy
        - Your **cash balance decreases** by the amount you spent
        - You **receive cryptocurrency** based on current market price
        - The new investment **appears in your portfolio**
        - You can **track its value** as prices change
        
        ### Example Purchase
        **Scenario**: You want to buy $100 worth of Bitcoin
        1. Select "Bitcoin (BTC)" from dropdown
        2. Enter "100" in the amount field
        3. Click "Buy"
        4. If Bitcoin costs $50,000 per coin, you'll get 0.002 Bitcoin
        5. Your cash balance decreases by $100
        """)
    
    with st.expander("💰 How to Sell Cryptocurrency", expanded=False):
        st.markdown("""
        ### When to Consider Selling
        
        - **Profit Taking**: When you've made good gains and want to secure profits
        - **Loss Cutting**: When an investment is losing money and you want to limit losses
        - **Rebalancing**: To adjust your portfolio allocation
        - **Cash Needs**: When you need money for other purposes
        
        ### Step-by-Step Selling Process
        
        #### Step 1: Find Your Holdings
        1. Go to **"💼 Portfolio"** page
        2. Look for **"Portfolio Positions"** section
        3. Find the cryptocurrency you want to sell
        
        #### Step 2: Choose Selling Method
        
        **Option A: Sell by Dollar Amount**
        1. Click **"Sell $"** button next to the cryptocurrency
        2. Enter how much **dollar value** you want to sell
        3. Example: Sell $50 worth of your Bitcoin
        
        **Option B: Sell by Percentage**
        1. Click **"Sell %"** button
        2. Choose what percentage to sell:
           - 25% = Sell one quarter
           - 50% = Sell half
           - 100% = Sell everything
        
        #### Step 3: Review the Sale
        1. **Check the details** before confirming
        2. See how much cryptocurrency you're selling
        3. See how much cash you'll receive
        4. **Click "Confirm Sale"**
        
        #### What Happens After You Sell
        - Your **cryptocurrency amount decreases**
        - Your **cash balance increases**
        - You **realize any profit or loss**
        - The transaction **appears in your history**
        
        ### Selling Tips
        
        ✅ **Good Practices**:
        - Don't panic sell during temporary dips
        - Consider selling in portions (not all at once)
        - Have a plan before you buy (when will you sell?)
        
        ❌ **Avoid**:
        - Emotional selling based on fear
        - Selling everything during market crashes
        - Constantly buying and selling (trading fees add up)
        """)
    
    with st.expander("📊 Understanding Portfolio Performance", expanded=False):
        st.markdown("""
        ### Key Performance Metrics
        
        #### 1. Total Portfolio Value
        - **What it is**: Current worth of all your investments
        - **How it's calculated**: (Quantity of each coin × Current price) + Cash balance
        - **Example**: 0.1 Bitcoin × $50,000 + $500 cash = $5,500 total value
        
        #### 2. Total Return (Profit/Loss)
        - **What it is**: How much money you've made or lost
        - **Green numbers** = You're making money
        - **Red numbers** = You're losing money
        - **Example**: Invested $1,000, now worth $1,200 = +$200 return
        
        #### 3. Percentage Return
        - **What it is**: Your return as a percentage of original investment
        - **Formula**: (Current Value - Original Cost) ÷ Original Cost × 100
        - **Example**: $200 profit on $1,000 investment = 20% return
        
        #### 4. Individual Coin Performance
        Each cryptocurrency in your portfolio shows:
        - **Current value** in dollars
        - **Quantity owned**
        - **Average buy price** (what you paid on average)
        - **Current market price**
        - **Profit/loss** for that specific coin
        
        ### Reading Portfolio Charts
        
        #### Portfolio Value Chart
        - **Shows** how your total portfolio value changed over time
        - **Green area** = Your portfolio value
        - **Line trends**:
          - Upward = Portfolio growing
          - Downward = Portfolio declining
          - Flat = Stable value
        
        #### Asset Allocation Chart (Pie Chart)
        - **Shows** what percentage of your portfolio is each cryptocurrency
        - **Helps you see** if you're too concentrated in one coin
        - **Example**: 50% Bitcoin, 30% Ethereum, 20% Cardano
        
        ### Portfolio Health Indicators
        
        #### Diversification
        - **Good**: Spread across multiple cryptocurrencies
        - **Risky**: Too much in one cryptocurrency (over 50%)
        - **Balanced**: 5-10 different cryptocurrencies
        
        #### Cash Allocation
        - **Keep some cash** available for opportunities
        - **Typical range**: 5-20% of portfolio in cash
        - **Benefits**: Can buy dips, reduces overall risk
        """)
    
    with st.expander("🎯 Portfolio Strategies for Beginners", expanded=False):
        st.markdown("""
        ### Strategy 1: Dollar-Cost Averaging (DCA)
        
        **What it is**: Invest the same dollar amount regularly, regardless of price
        
        **How it works**:
        1. Choose an amount (e.g., $100 per week)
        2. Buy the same amount every week/month
        3. Sometimes you buy when prices are high, sometimes when low
        4. Over time, your average cost evens out
        
        **Benefits**:
        - Reduces impact of volatility
        - Removes emotion from investing
        - Good for beginners
        - Can be automated
        
        **Example**: Invest $100 in Bitcoin every Friday for a year
        
        ### Strategy 2: Buy and Hold (HODL)
        
        **What it is**: Buy cryptocurrencies and hold them for a long time
        
        **How it works**:
        1. Research and choose quality cryptocurrencies
        2. Buy them when you have extra money
        3. Hold for months or years
        4. Don't sell during temporary dips
        
        **Benefits**:
        - Simple strategy
        - Less stressful than day trading
        - Historically effective for quality assets
        - Lower transaction fees
        
        ### Strategy 3: Balanced Portfolio
        
        **What it is**: Spread investments across different types of cryptocurrencies
        
        **Example allocation**:
        - 40% Bitcoin (stable, widely accepted)
        - 30% Ethereum (smart contracts, DeFi)
        - 15% Large-cap altcoins (Cardano, Solana)
        - 10% Small-cap opportunities
        - 5% Cash for opportunities
        
        **Benefits**:
        - Reduces risk
        - Exposure to different growth opportunities
        - Can use app's rebalancing feature
        
        ### Strategy 4: Growth vs. Stability Mix
        
        **Conservative (Lower Risk)**:
        - 60% Bitcoin
        - 25% Ethereum
        - 10% Established altcoins
        - 5% Cash
        
        **Aggressive (Higher Risk/Reward)**:
        - 30% Bitcoin
        - 30% Ethereum
        - 25% Growth altcoins
        - 15% Small-cap/new projects
        
        ### Which Strategy is Right for You?
        
        **Choose Dollar-Cost Averaging if**:
        - You're completely new to crypto
        - You want to reduce risk
        - You have regular income to invest
        
        **Choose Buy and Hold if**:
        - You believe in long-term crypto growth
        - You don't want to actively manage investments
        - You can handle volatility without panicking
        
        **Choose Balanced Portfolio if**:
        - You want moderate risk/reward
        - You have time to research different coins
        - You want to use the app's rebalancing features
        """)
    
    with st.expander("🚨 Common Portfolio Mistakes to Avoid", expanded=False):
        st.markdown("""
        ### Mistake 1: Emotional Trading
        
        **What it looks like**:
        - Buying when prices are skyrocketing (FOMO - Fear of Missing Out)
        - Selling everything when prices drop (panic selling)
        - Constantly checking prices and making impulsive decisions
        
        **How to avoid**:
        - Have a plan before you invest
        - Set alerts instead of constantly watching
        - Remember that volatility is normal in crypto
        - Use the app's automated features to reduce emotional decisions
        
        ### Mistake 2: Putting All Money in One Coin
        
        **Why it's risky**:
        - If that one coin crashes, you lose everything
        - You miss out on gains from other coins
        - Higher stress and volatility
        
        **How to avoid**:
        - Spread investments across at least 3-5 different cryptocurrencies
        - Use the Portfolio Rebalancer feature
        - Follow the allocation strategies mentioned above
        
        ### Mistake 3: Investing More Than You Can Afford
        
        **Warning signs**:
        - Using rent or bill money to invest
        - Borrowing money to invest
        - Feeling stressed about your investments
        - Needing the money back within a few months
        
        **Safe approach**:
        - Only invest "extra" money
        - Have 3-6 months of expenses in regular savings first
        - Start small and gradually increase
        - Consider crypto as high-risk part of overall financial plan
        
        ### Mistake 4: Not Having a Plan
        
        **Problems with no plan**:
        - Don't know when to sell
        - Make random, emotional decisions
        - No clear goals or timeline
        
        **How to create a plan**:
        1. **Set goals**: What do you want to achieve?
        2. **Set timeline**: How long will you invest?
        3. **Set allocation**: How much in each cryptocurrency?
        4. **Set rules**: When will you take profits? Cut losses?
        5. **Review regularly**: Update plan as you learn more
        
        ### Mistake 5: Ignoring Security
        
        **Security risks**:
        - Using weak passwords
        - Not logging out on shared computers
        - Falling for scams or fake websites
        
        **Stay secure**:
        - Use strong, unique passwords
        - Never share login information
        - Be suspicious of "get rich quick" schemes
        - Only use legitimate exchanges and apps
        """)
    
    # Quick action buttons
    st.markdown("---")
    st.markdown("### 🎯 Next Steps")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("⚖️ Learn Portfolio Rebalancing", use_container_width=True):
            st.session_state.tutorial_section = "rebalancing"
            st.rerun()
    
    with col2:
        if st.button("🤖 Set Up Auto-Investor", use_container_width=True):
            st.session_state.tutorial_section = "auto_investor"  
            st.rerun()
    
    with col3:
        if st.button("📊 Learn Analysis Tools", use_container_width=True):
            st.session_state.tutorial_section = "analysis"
            st.rerun()

def show_analysis_tools_detailed():
    """Detailed analysis tools tutorial"""
    
    # Back button
    if st.button("← Back to Tutorial Overview"):
        st.session_state.tutorial_section = "overview"
        st.rerun()
    
    st.markdown("# 📊 Analysis Tools - Complete Guide")
    
    st.info("📈 Learn how to read charts, understand market trends, and use technical analysis to make better investment decisions.")
    
    with st.expander("📈 Understanding Price Charts", expanded=True):
        st.markdown("""
        ### What Are Price Charts?
        
        Price charts show how cryptocurrency prices have changed over time. Think of them like a visual history of price movements.
        
        ### Basic Chart Elements
        
        #### 1. Price Axis (Vertical/Y-axis)
        - **Left side** of the chart
        - Shows the **price in dollars**
        - Higher = more expensive, Lower = less expensive
        
        #### 2. Time Axis (Horizontal/X-axis)
        - **Bottom** of the chart
        - Shows **time periods** (hours, days, weeks, months)
        - Left = older time, Right = more recent time
        
        #### 3. Price Line
        - **Connects price points** over time
        - **Green/upward** = price went up
        - **Red/downward** = price went down
        - **Flat** = price stayed the same
        
        ### Chart Time Periods
        
        - **1 Hour**: Very short-term, shows recent price movements
        - **1 Day**: Good for day trading and short-term analysis
        - **1 Week**: Shows recent trends and patterns
        - **1 Month**: Medium-term trends and cycles
        - **3 Months**: Longer-term trends
        - **1 Year**: Annual performance and major trends
        - **All Time**: Complete history since coin's creation
        
        ### Reading Chart Patterns
        
        #### Uptrend (Bull Market)
        - **Higher highs** and **higher lows**
        - Price generally **moving up** over time
        - **Good sign** for investors
        
        #### Downtrend (Bear Market)
        - **Lower highs** and **lower lows**
        - Price generally **moving down** over time
        - **Caution** - might want to wait or sell
        
        #### Sideways/Consolidation
        - Price **moving sideways** in a range
        - **Neither clearly up nor down**
        - Often **precedes big moves** up or down
        """)
    
    with st.expander("🎯 Technical Indicators Explained", expanded=False):
        st.markdown("""
        ### What Are Technical Indicators?
        
        Technical indicators are **mathematical calculations** based on price and volume data. They help identify trends, momentum, and potential turning points.
        
        ### Most Important Indicators for Beginners
        
        #### 1. Moving Averages (MA)
        
        **What it is**: Average price over a specific number of days
        
        **Simple Moving Average (SMA)**:
        - **20-day SMA**: Average price over last 20 days
        - **50-day SMA**: Average price over last 50 days
        - **200-day SMA**: Average price over last 200 days
        
        **How to use**:
        - **Price above MA** = Generally bullish (good)
        - **Price below MA** = Generally bearish (caution)
        - **MA sloping up** = Uptrend
        - **MA sloping down** = Downtrend
        
        **Golden Cross**: When 50-day MA crosses above 200-day MA (very bullish)
        **Death Cross**: When 50-day MA crosses below 200-day MA (very bearish)
        
        #### 2. RSI (Relative Strength Index)
        
        **What it is**: Shows if a cryptocurrency is overbought or oversold
        
        **Scale**: 0 to 100
        - **Above 70** = Overbought (might go down soon)
        - **Below 30** = Oversold (might go up soon)
        - **30-70** = Normal range
        
        **How to use**:
        - **RSI > 70**: Consider selling or waiting
        - **RSI < 30**: Consider buying opportunity
        - **RSI trending up**: Momentum building
        - **RSI trending down**: Momentum weakening
        
        #### 3. MACD (Moving Average Convergence Divergence)
        
        **What it is**: Shows relationship between two moving averages
        
        **Components**:
        - **MACD Line**: Difference between 12-day and 26-day moving averages
        - **Signal Line**: 9-day moving average of MACD line
        - **Histogram**: Difference between MACD and Signal lines
        
        **Key Signals**:
        - **MACD crosses above Signal**: Bullish signal (consider buying)
        - **MACD crosses below Signal**: Bearish signal (consider selling)
        - **MACD above zero**: Generally bullish
        - **MACD below zero**: Generally bearish
        
        #### 4. Bollinger Bands
        
        **What it is**: Shows price volatility and potential reversal points
        
        **Components**:
        - **Middle Band**: 20-day moving average
        - **Upper Band**: Middle band + (2 × standard deviation)
        - **Lower Band**: Middle band - (2 × standard deviation)
        
        **How to use**:
        - **Price touching upper band**: Might be overbought
        - **Price touching lower band**: Might be oversold
        - **Bands widening**: Increasing volatility
        - **Bands narrowing**: Decreasing volatility (often precedes big moves)
        
        ### Volume Analysis
        
        **What is Volume?**: Number of coins traded in a specific time period
        
        **Why it matters**:
        - **High volume + price increase** = Strong bullish signal
        - **High volume + price decrease** = Strong bearish signal
        - **Low volume** = Weak signal, less reliable
        - **Volume confirms trends** = Makes signals more trustworthy
        """)
    
    with st.expander("🔍 Market Analysis Features in the App", expanded=False):
        st.markdown("""
        ### How to Access Analysis Tools
        
        1. **Click "📈 Technical Analysis"** in the left menu
        2. **Select a cryptocurrency** to analyze
        3. **Choose time period** for your analysis
        4. **View charts and indicators**
        
        ### Dashboard Analysis Features
        
        #### Price Charts
        - **Interactive charts** you can zoom and pan
        - **Multiple time periods** from 1 hour to all-time
        - **Hover for details** - see exact prices and dates
        
        #### Technical Indicators
        - **Moving averages** overlaid on price charts
        - **RSI indicator** below main chart
        - **MACD histogram** and signal lines
        - **Volume bars** at bottom of charts
        
        #### Market Overview
        - **Top gainers and losers** of the day
        - **Market cap changes** across all cryptocurrencies
        - **Fear & Greed Index** (market sentiment)
        - **Trending coins** with unusual activity
        
        ### Investment Opportunities Page
        
        #### AI Analysis
        - **Automatically analyzes** hundreds of cryptocurrencies
        - **Scores opportunities** based on technical indicators
        - **Identifies breakouts** and trend reversals
        - **Risk assessment** for each opportunity
        
        #### Filtering and Sorting
        - **Filter by market cap** (large, medium, small caps)
        - **Sort by score** or potential return
        - **Filter by risk level** (conservative to aggressive)
        - **Search specific coins** you're interested in
        
        ### Using Analysis for Investment Decisions
        
        #### For Buying Decisions
        1. **Check overall trend** - is it going up or down?
        2. **Look at RSI** - is it oversold (good buying opportunity)?
        3. **Check volume** - is there strong buying interest?
        4. **Review moving averages** - is price above key levels?
        5. **Use opportunities page** - what does AI recommend?
        
        #### For Selling Decisions
        1. **Check if RSI is overbought** (above 70)
        2. **Look for bearish MACD crossover**
        3. **See if price hit upper Bollinger Band**
        4. **Check if volume is decreasing** on price increases
        5. **Review your profit targets** - are you happy with gains?
        
        #### For Risk Management  
        1. **Set stop losses** below key support levels
        2. **Don't ignore bearish signals** even if you like the coin
        3. **Use multiple indicators** - don't rely on just one
        4. **Consider market-wide trends** - individual coins follow overall market
        """)
    
    with st.expander("📚 Learning to Read Market Sentiment", expanded=False):
        st.markdown("""
        ### What is Market Sentiment?
        
        Market sentiment is the **overall feeling** of investors about cryptocurrency markets. It can be:
        - **Bullish** (optimistic, expecting prices to rise)
        - **Bearish** (pessimistic, expecting prices to fall)
        - **Neutral** (uncertain, mixed feelings)
        
        ### Sentiment Indicators in the App
        
        #### Fear & Greed Index
        - **Scale**: 0 (Extreme Fear) to 100 (Extreme Greed)
        - **0-25**: Extreme Fear (might be buying opportunity)
        - **25-45**: Fear (cautious optimism)
        - **45-55**: Neutral
        - **55-75**: Greed (be cautious)
        - **75-100**: Extreme Greed (consider taking profits)
        
        #### Market Cap Trends
        - **Total crypto market growing** = Generally bullish
        - **Market cap shrinking** = Generally bearish
        - **Bitcoin dominance increasing** = Money flowing to "safe" crypto
        - **Altcoin season** = Money flowing to smaller cryptocurrencies
        
        #### Volume Patterns
        - **Increasing volume on up days** = Healthy bull market
        - **High volume on down days** = Panic selling, might bounce
        - **Low volume in general** = Lack of interest, be cautious
        - **Volume spikes** = Something important happening
        
        ### News and Fundamental Analysis
        
        #### Positive News (Bullish)
        - **Major companies adopting crypto**
        - **Positive regulatory developments**
        - **Technology improvements and upgrades**
        - **Institutional investment announcements**
        
        #### Negative News (Bearish)
        - **Regulatory crackdowns**
        - **Exchange hacks or shutdowns**
        - **Major investors selling large amounts**
        - **Technical problems or network issues**
        
        ### Combining Technical and Sentiment Analysis
        
        #### Strong Buy Signals
        - **Technical indicators bullish** + **Positive sentiment**
        - **Oversold RSI** + **Good news coming out**
        - **Golden cross** + **Increasing institutional interest**
        
        #### Strong Sell Signals
        - **Technical indicators bearish** + **Negative sentiment**
        - **Overbought RSI** + **Bad news or FUD (Fear, Uncertainty, Doubt)**
        - **Death cross** + **Regulatory concerns**
        
        #### Mixed Signals (Be Cautious)
        - **Technical says buy** but **sentiment is very negative**
        - **Great news** but **technical indicators bearish**
        - **When in doubt, wait for clearer signals**
        """)
    
    # Quick action buttons
    st.markdown("---")
    st.markdown("### 🎯 Practice Your Analysis Skills")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📈 Go to Technical Analysis", use_container_width=True):
            st.session_state.tutorial_section = "overview"
            st.rerun()
    
    with col2:
        if st.button("💎 Check Investment Opportunities", use_container_width=True):
            st.session_state.tutorial_section = "overview"
            st.rerun()
    
    with col3:
        if st.button("🔔 Set Up Price Alerts", use_container_width=True):
            st.session_state.tutorial_section = "alerts"
            st.rerun()

def show_exchange_setup_detailed():
    """Detailed exchange setup tutorial"""
    
    # Back button
    if st.button("← Back to Tutorial Overview"):
        st.session_state.tutorial_section = "overview"
        st.rerun()
    
    st.markdown("# 🔗 Exchange Setup - Complete Guide")
    
    st.warning("⚠️ **Advanced Feature**: Connecting real exchanges involves real money and trading. Make sure you understand the risks before proceeding.")
    
    with st.expander("🏦 What Are Cryptocurrency Exchanges?", expanded=True):
        st.markdown("""
        ### Understanding Exchanges
        
        **Cryptocurrency exchanges** are platforms where you can buy, sell, and trade cryptocurrencies with real money.
        
        ### Types of Exchanges
        
        #### Centralized Exchanges (CEX)
        - **Run by companies** like Coinbase, Crypto.com
        - **Easier to use** for beginners
        - **Better customer support**
        - **More regulated** and secure
        - **This app supports**: Coinbase and Crypto.com
        
        #### Decentralized Exchanges (DEX)
        - **Run by smart contracts** on blockchain
        - **More complex** to use
        - **No customer support**
        - **Not supported** by this app yet
        
        ### Why Connect Exchanges to This App?
        
        #### Benefits
        - **View real portfolio** from your exchange accounts
        - **Execute real trades** through the app
        - **Combine paper trading with real trading**
        - **Use app's analysis tools** for real investments
        - **Automated trading** with real money (advanced)
        
        #### Requirements
        - **Must have account** with supported exchange
        - **Need API keys** from your exchange
        - **Understand trading risks** with real money
        - **Start with small amounts** to test
        """)
    
    with st.expander("🔵 Setting Up Coinbase Advanced Trade", expanded=False):
        st.markdown("""
        ### Step 1: Create Coinbase Account
        
        If you don't have a Coinbase account:
        1. **Go to** [coinbase.com](https://coinbase.com)
        2. **Click "Sign Up"**
        3. **Provide required information** (email, phone, ID verification)
        4. **Complete identity verification** (required by law)
        5. **Add payment method** (bank account or card)
        
        ### Step 2: Upgrade to Advanced Trade
        
        1. **Log into** your Coinbase account
        2. **Look for "Advanced Trade"** or "Coinbase Pro" option
        3. **Upgrade your account** (usually free)
        4. **This gives you API access** needed for the app
        
        ### Step 3: Create API Keys
        
        #### Navigate to API Settings
        1. **Click your profile icon** (top right)
        2. **Select "API"** from dropdown menu
        3. **Or go directly to**: coinbase.com/settings/api
        
        #### Create New API Key
        1. **Click "New API Key"**
        2. **Give it a name** like "Crypto Monitor App"
        3. **Select permissions**:
           - ✅ **View** (required to see balances)
           - ✅ **Trade** (required to buy/sell)
           - ❌ **Transfer** (not needed, keep unchecked for security)
        
        #### Security Settings
        1. **Add IP restrictions** if you know your IP address
        2. **Set spending limits** if available (recommended)
        3. **Enable 2FA** if not already enabled
        4. **Click "Create API Key"**
        
        #### Save Your Keys
        1. **Copy and save API Key** immediately
        2. **Copy and save API Secret** immediately
        3. **Store them securely** - you won't see the secret again
        4. **Don't share** these keys with anyone
        
        ### Step 4: Connect to App
        
        1. **Go to "🔗 Exchange Connections"** in this app
        2. **Click "Add Connection"**
        3. **Select "Coinbase Advanced Trade"**
        4. **Enter your API Key and Secret**
        5. **Click "Test Connection"** first
        6. **If successful, click "Save & Connect"**
        
        ### Step 5: Verify Connection
        
        1. **Check connection status** shows "Connected"
        2. **View your live portfolio** in the Portfolio Overview tab
        3. **Test with small trade** if desired
        4. **Monitor for any errors**
        """)
    
    with st.expander("🔷 Setting Up Crypto.com Exchange", expanded=False):
        st.markdown("""
        ### Step 1: Create Crypto.com Account
        
        If you don't have a Crypto.com account:
        1. **Go to** [crypto.com/exchange](https://crypto.com/exchange)
        2. **Click "Sign Up"**
        3. **Complete registration** and verification
        4. **Download Crypto.com app** (optional but recommended)
        5. **Add funds** to your account
        
        ### Step 2: Access API Management
        
        1. **Log into** Crypto.com Exchange
        2. **Go to account settings**
        3. **Find "API Management"** section
        4. **May need to complete additional verification**
        
        ### Step 3: Create API Key
        
        #### Generate New Key
        1. **Click "Create API Key"**
        2. **Give it a descriptive name** like "Crypto Monitor"
        3. **Select permissions**:
           - ✅ **Read** (view balances and orders)
           - ✅ **Trade** (place and cancel orders)
           - ❌ **Withdraw** (not needed for this app)
        
        #### Security Configuration
        1. **Set IP restrictions** if you know your IP
        2. **Enable all security features** available
        3. **Complete 2FA verification**
        4. **Set daily limits** if available
        
        #### Save Credentials
        1. **Copy API Key** immediately
        2. **Copy API Secret** immediately
        3. **Store securely** - secret shown only once
        4. **Note any additional requirements**
        
        ### Step 4: Connect to App
        
        1. **Navigate to "🔗 Exchange Connections"**
        2. **Click "Add Connection"**
        3. **Select "Crypto.com Exchange"**
        4. **Enter API Key and Secret**
        5. **Test connection first**
        6. **Save if test successful**
        
        ### Step 5: Verify Setup
        
        1. **Confirm "Connected" status**
        2. **Check portfolio sync**
        3. **Verify balance accuracy**
        4. **Test small transaction if comfortable**
        """)
    
    with st.expander("🛡️ Security and Safety Guidelines", expanded=False):
        st.markdown("""
        ### API Key Security
        
        #### Treat API Keys Like Passwords
        - **Never share** API keys with anyone
        - **Don't post** them online or in forums
        - **Store securely** - use password manager if possible
        - **Regenerate regularly** (every few months)
        
        #### Permission Management
        - **Only grant necessary permissions**
        - **Avoid "Withdraw" permissions** unless absolutely needed
        - **Use separate keys** for different apps/purposes
        - **Monitor key usage** regularly
        
        ### Exchange Account Security
        
        #### Two-Factor Authentication (2FA)
        - **Enable 2FA** on all exchange accounts
        - **Use authenticator app** rather than SMS when possible
        - **Backup your 2FA codes** securely
        - **Never disable 2FA** for convenience
        
        #### Strong Account Practices
        - **Use unique, strong passwords**
        - **Enable all available security features**
        - **Regularly check account activity**
        - **Set up account alerts** for logins and trades
        
        ### Trading Safety
        
        #### Start Small
        - **Test with small amounts** first
        - **Understand all features** before large trades
        - **Practice with paper trading** in the app first
        - **Gradually increase** as you gain confidence
        
        #### Risk Management
        - **Set position limits** on exchange if available
        - **Don't trade more than you can afford to lose**
        - **Have stop-loss strategies**
        - **Monitor trades actively** when starting
        
        ### Red Flags and Scams
        
        #### Legitimate vs. Fake
        ✅ **Real exchanges**:
        - Have proper URLs (coinbase.com, crypto.com)
        - Require identity verification
        - Have customer support
        - Are regulated in major jurisdictions
        
        ❌ **Fake/scam exchanges**:
        - Offer unrealistic returns
        - Don't require verification
        - Have poor websites or apps
        - Promise guaranteed profits
        
        #### Phishing Protection
        - **Always type URLs manually** or use bookmarks
        - **Check for HTTPS and correct spelling**
        - **Never click links in emails** claiming to be from exchanges
        - **Verify any suspicious communications** with official support
        """)
    
    with st.expander("⚡ Using Live Trading Features", expanded=False):
        st.markdown("""
        ### Once Connected: What You Can Do
        
        #### Portfolio Viewing
        - **See real balances** from your exchange accounts
        - **Track live portfolio performance**
        - **Compare with paper trading portfolio**
        - **Monitor real-time changes**
        
        #### Live Trading
        - **Place market orders** through the app
        - **Buy and sell** cryptocurrencies with real money
        - **Use app's analysis tools** for real investments
        - **Execute trades** based on app recommendations
        
        #### Risk Management
        - **All trades require confirmation**
        - **Clear warnings** for real money trades
        - **Position size limits** if set on exchange
        - **Trade history tracking**
        
        ### Trading Best Practices
        
        #### Before Your First Real Trade
        1. **Practice extensively** with paper trading
        2. **Understand all app features**
        3. **Start with very small amounts** ($10-50)
        4. **Have clear goals** and exit strategies
        5. **Check exchange fees** and understand costs
        
        #### During Trading
        1. **Double-check all details** before confirming
        2. **Monitor trades actively**
        3. **Don't panic** if prices move against you initially
        4. **Keep learning** and adjusting strategies
        5. **Track performance** and learn from results
        
        #### After Trading
        1. **Review trade results** regularly
        2. **Learn from both wins and losses**
        3. **Adjust strategies** based on experience
        4. **Keep detailed records** for taxes if applicable
        5. **Stay updated** on market conditions
        
        ### Troubleshooting Connection Issues
        
        #### Common Problems
        - **API keys not working**: Check permissions and regenerate if needed
        - **Connection timeouts**: Exchange servers may be busy, try again
        - **Balance not showing**: May take time to sync, refresh connection
        - **Trades failing**: Check account funds and exchange status
        
        #### Getting Help
        1. **Check app's Help section** first
        2. **Verify exchange account status**
        3. **Check exchange API documentation**
        4. **Contact exchange support** for account issues
        5. **Regenerate API keys** if persistent problems
        """)
    
    # Quick action buttons
    st.markdown("---")
    st.markdown("### 🎯 Next Steps")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔗 Go to Exchange Connections", use_container_width=True):
            st.session_state.tutorial_section = "overview"
            st.rerun()
    
    with col2:
        if st.button("💼 Practice with Portfolio", use_container_width=True):
            st.session_state.tutorial_section = "portfolio"
            st.rerun()
    
    with col3:
        if st.button("🤖 Learn Auto-Investor", use_container_width=True):
            st.session_state.tutorial_section = "auto_investor"
            st.rerun()

def show_auto_investor_detailed():
    """Detailed auto-investor tutorial"""
    
    # Back button
    if st.button("← Back to Tutorial Overview"):
        st.session_state.tutorial_section = "overview"
        st.rerun()
    
    st.markdown("# 🤖 Auto-Investor - Complete Guide")
    
    st.info("🚀 Learn how to set up automated investing to find and buy promising cryptocurrencies automatically using AI analysis.")
    
    st.markdown("*This feature will be covered in detail - coming soon!*")

def show_rebalancing_detailed():
    """Detailed portfolio rebalancing tutorial"""
    
    # Back button
    if st.button("← Back to Tutorial Overview"):
        st.session_state.tutorial_section = "overview"
        st.rerun()
    
    st.markdown("# ⚖️ Portfolio Rebalancing - Complete Guide")
    
    st.info("📊 Learn how to keep your portfolio balanced using professional investment strategies.")
    
    st.markdown("*This feature will be covered in detail - coming soon!*")

def show_alerts_detailed():
    """Detailed alerts tutorial"""
    
    # Back button
    if st.button("← Back to Tutorial Overview"):
        st.session_state.tutorial_section = "overview"
        st.rerun()
    
    st.markdown("# 🔔 Alerts & Notifications - Complete Guide")
    
    st.info("📱 Learn how to set up price alerts and notifications to stay informed about market movements.")
    
    st.markdown("*This feature will be covered in detail - coming soon!*")

def show_mobile_app_detailed():
    """Detailed mobile app tutorial"""
    
    # Back button
    if st.button("← Back to Tutorial Overview"):
        st.session_state.tutorial_section = "overview"
        st.rerun()
    
    st.markdown("# 📱 Mobile App - Complete Guide")
    
    st.info("📲 Learn how to download and use the mobile APK version on your Android device.")
    
    st.markdown("*This feature will be covered in detail - coming soon!*")