import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time

# Import our utilities
from utils.crypto_api import CryptoAPI
from utils.investment_analyzer import InvestmentAnalyzer
from utils.auto_investor import AutoInvestor

def show_auto_investor():
    """Auto-Investment page for automatic portfolio management"""
    
    st.title("🤖 Auto-Investment System")
    st.markdown("Automatically invest in the best cryptocurrency opportunities based on AI analysis.")
    
    # Initialize services
    if 'crypto_api' not in st.session_state:
        st.session_state.crypto_api = CryptoAPI()
    if 'investment_analyzer' not in st.session_state:
        st.session_state.investment_analyzer = InvestmentAnalyzer(st.session_state.crypto_api)
    if 'auto_investor' not in st.session_state:
        st.session_state.auto_investor = AutoInvestor(
            st.session_state.portfolio,
            st.session_state.investment_analyzer,
            st.session_state.crypto_api
        )
    
    auto_investor = st.session_state.auto_investor
    
    # Get auto-investment status
    status = auto_investor.get_auto_investment_status()
    
    # Control panel
    st.header("🎛️ Auto-Investment Control Panel")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🚀 Run Auto-Investment Now", type="primary"):
            with st.spinner("Analyzing markets and making investments..."):
                result = auto_investor.force_investment_check()
                
                if result['status'] == 'completed':
                    st.success(f"✅ {result['message']}")
                    if result['investments']:
                        st.write("**New Investments Made:**")
                        for inv in result['investments']:
                            st.write(f"• {inv['name']} ({inv['symbol'].upper()}): ${inv['amount']:.2f}")
                            st.write(f"  Reason: {inv['reasoning']}")
                            if 'top_platforms' in inv and inv['top_platforms']:
                                st.write(f"  🏪 Available on: {', '.join(inv['top_platforms'])}")
                            else:
                                st.write(f"  🏪 Available on: Binance, KuCoin, Gate.io")
                elif result['status'] == 'insufficient_funds':
                    st.warning(f"⚠️ {result['message']}")
                elif result['status'] == 'max_positions':
                    st.info(f"ℹ️ {result['message']}")
                else:
                    st.error(f"❌ {result['message']}")
    
    with col2:
        auto_enabled = st.checkbox("🔄 Enable Auto-Investment", value=True)
        if auto_enabled:
            st.success("Auto-investment is ACTIVE")
        else:
            st.warning("Auto-investment is DISABLED")
    
    with col3:
        st.metric("Next Check", status['next_check'])
        st.metric("Current Positions", f"{status['current_positions']}/{status['max_positions']}")
    
    # Quick investment amount presets
    st.header("💰 Investment Amount Settings")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🐣 Conservative\n$500/$250"):
            auto_investor.configure_auto_investment(
                established_coin_amount=500,
                shitcoin_amount=250,
                max_position_size=1000
            )
            st.success("Set to Conservative mode!")
            st.rerun()
    
    with col2:
        if st.button("💼 Balanced\n$1000/$500"):
            auto_investor.configure_auto_investment(
                established_coin_amount=1000,
                shitcoin_amount=500,
                max_position_size=2000
            )
            st.success("Set to Balanced mode!")
            st.rerun()
    
    with col3:
        if st.button("🚀 Aggressive\n$2500/$1000"):
            auto_investor.configure_auto_investment(
                established_coin_amount=2500,
                shitcoin_amount=1000,
                max_position_size=5000
            )
            st.success("Set to Aggressive mode!")
            st.rerun()
    
    with col4:
        if st.button("🎲 High Roller\n$5000/$2000"):
            auto_investor.configure_auto_investment(
                established_coin_amount=5000,
                shitcoin_amount=2000,
                max_position_size=10000
            )
            st.success("Set to High Roller mode!")
            st.rerun()
    
    # Current investment settings display
    st.subheader("Current Settings")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Established Coins", f"${auto_investor.established_coin_amount}")
    
    with col2:
        st.metric("Shitcoins", f"${auto_investor.shitcoin_amount}")
    
    with col3:
        st.metric("Max Position Size", f"${auto_investor.max_position_size}")
    
    with col4:
        avg_investment = (auto_investor.established_coin_amount + auto_investor.shitcoin_amount) / 2
        total_potential = auto_investor.max_positions * avg_investment
        st.metric("Max Total Investment", f"${total_potential:,.0f}")
    
    # Quick adjustment sliders
    st.subheader("Quick Adjustments")
    col1, col2 = st.columns(2)
    
    with col1:
        quick_established = st.slider(
            "Established Coin Amount ($)",
            min_value=100,
            max_value=10000,
            value=auto_investor.established_coin_amount,
            step=100
        )
        
    with col2:
        quick_shitcoin = st.slider(
            "Shitcoin Amount ($)",
            min_value=50,
            max_value=5000,
            value=auto_investor.shitcoin_amount,
            step=50
        )
    
    if st.button("🔄 Update Investment Amounts"):
        auto_investor.configure_auto_investment(
            established_coin_amount=quick_established,
            shitcoin_amount=quick_shitcoin
        )
        st.success(f"Updated! Established: ${quick_established}, Shitcoins: ${quick_shitcoin}")
        st.rerun()
    
    # Configuration section
    st.header("⚙️ Advanced Configuration")
    
    with st.expander("Auto-Investment Settings", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Investment Amounts")
            max_positions = st.number_input(
                "Maximum Positions",
                value=status['max_positions'],
                min_value=5,
                max_value=25,
                help="Maximum number of positions in portfolio"
            )
            
            investment_per_coin = st.number_input(
                "Base Investment per Coin ($)",
                value=auto_investor.investment_per_coin,
                min_value=100,
                max_value=10000,
                step=100,
                help="Base amount to invest in each opportunity"
            )
            
            max_position_size = st.number_input(
                "Maximum per Position ($)",
                value=auto_investor.max_position_size,
                min_value=500,
                max_value=20000,
                step=500,
                help="Maximum amount to invest in a single position"
            )
            
            cooldown_hours = st.number_input(
                "Check Frequency (hours)",
                value=status['cooldown_hours'],
                min_value=1,
                max_value=168,
                help="How often to check for new investments"
            )
        
        with col2:
            st.subheader("Risk Allocation")
            shitcoin_allocation = st.slider(
                "Shitcoin Allocation (%)",
                min_value=0,
                max_value=50,
                value=int(auto_investor.shitcoin_allocation * 100),
                help="Percentage of investments allocated to high-risk shitcoins"
            )
            
            st.subheader("Investment Amounts by Type")
            established_amount = st.number_input(
                "Established Coins ($)",
                value=auto_investor.investment_per_coin,
                min_value=100,
                max_value=10000,
                step=100,
                help="Amount to invest in each established coin"
            )
            
            shitcoin_amount = st.number_input(
                "Shitcoins ($)",
                value=min(auto_investor.investment_per_coin // 2, 1000),
                min_value=50,
                max_value=5000,
                step=50,
                help="Amount to invest in each shitcoin (typically smaller)"
            )
            
            min_score_threshold = st.slider(
                "Minimum Score for Established Coins",
                min_value=5.0,
                max_value=9.0,
                value=auto_investor.min_score_threshold,
                step=0.1,
                help="Minimum investment score required for established coins"
            )
            
            shitcoin_min_score = st.slider(
                "Minimum Score for Shitcoins",
                min_value=4.0,
                max_value=8.0,
                value=auto_investor.shitcoin_min_score,
                step=0.1,
                help="Minimum score required for shitcoin investments"
            )
        
        if st.button("💾 Save Configuration"):
            auto_investor.configure_auto_investment(
                max_positions=max_positions,
                investment_per_coin=investment_per_coin,
                established_coin_amount=established_amount,
                shitcoin_amount=shitcoin_amount,
                max_position_size=max_position_size,
                cooldown_hours=cooldown_hours,
                shitcoin_allocation=shitcoin_allocation / 100,
                min_score_threshold=min_score_threshold,
                shitcoin_min_score=shitcoin_min_score
            )
            st.success("Configuration saved!")
            st.rerun()
    
    # Status overview
    st.header("📊 Auto-Investment Status")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Available Cash", f"${status['available_cash']:.2f}")
    
    with col2:
        st.metric("Last Check", status['last_check'])
    
    with col3:
        st.metric("Established Allocation", status['allocation']['established_coins'])
    
    with col4:
        st.metric("Shitcoin Allocation", status['allocation']['shitcoins'])
    
    # Investment rules
    st.header("📋 Auto-Investment Rules")
    
    with st.expander("View Investment Criteria", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🏆 Established Coins")
            st.write("**Investment Criteria:**")
            st.write(f"• Investment score ≥ {auto_investor.min_score_threshold}/10")
            st.write("• Recommendation: STRONG BUY or BUY")
            st.write("• Market cap ≥ $1 billion")
            st.write("• Not already in portfolio")
            st.write("• Maximum 5 positions")
            st.write(f"• Investment range: $500 - ${auto_investor.max_position_size}")
        
        with col2:
            st.subheader("🎲 Shitcoins")
            st.write("**Investment Criteria:**")
            st.write(f"• Shitcoin score ≥ {auto_investor.shitcoin_min_score}/10")
            st.write("• Recommendation: HIGH or MODERATE POTENTIAL")
            st.write("• Market cap ≤ $100 million")
            st.write("• Trading volume ≥ $50,000")
            st.write("• Maximum 3 positions")
            st.write("• Investment range: $200 - $1,000")
    
    # Recent auto-investments (mock data for demonstration)
    st.header("📈 Recent Auto-Investments")
    
    # Get portfolio history to show recent auto-investments
    portfolio_positions = st.session_state.portfolio.get_positions()
    
    if portfolio_positions:
        st.subheader("Current Positions (Auto-Invested)")
        
        # Create a dataframe of current positions
        positions_data = []
        for pos in portfolio_positions:
            try:
                # Get current price for P&L calculation
                current_price = st.session_state.crypto_api.get_current_price(pos['symbol'].lower())
                if current_price:
                    market_value = current_price * pos['quantity']
                    cost_basis = pos['avg_price'] * pos['quantity']
                    pnl = market_value - cost_basis
                    pnl_pct = (pnl / cost_basis) * 100 if cost_basis > 0 else 0
                else:
                    market_value = pos['avg_price'] * pos['quantity']
                    pnl = 0
                    pnl_pct = 0
                
                positions_data.append({
                    'Symbol': pos['symbol'].upper(),
                    'Quantity': pos['quantity'],
                    'Avg Price': f"${pos['avg_price']:.4f}",
                    'Market Value': f"${market_value:.2f}",
                    'P&L': f"${pnl:.2f}",
                    'P&L %': f"{pnl_pct:+.1f}%",
                    'Type': 'Auto-Invested'  # All positions are considered auto-invested for demo
                })
            except Exception as e:
                print(f"Error processing position: {e}")
        
        if positions_data:
            positions_df = pd.DataFrame(positions_data)
            
            # Color code by P&L
            def color_pnl(val):
                if 'P&L' in val.name:
                    if val.startswith('+') or (val.startswith('$') and not val.startswith('$-')):
                        return 'background-color: #90EE90'  # Light green
                    elif val.startswith('-') or val.startswith('$-'):
                        return 'background-color: #FFB6C1'  # Light red
                return ''
            
            styled_df = positions_df.style.map(color_pnl)
            st.dataframe(styled_df, use_container_width=True)
        else:
            st.info("No positions found.")
    else:
        st.info("No auto-investments made yet. Click 'Run Auto-Investment Now' to start!")
    
    # Performance metrics
    if portfolio_positions:
        st.header("📊 Auto-Investment Performance")
        
        # Calculate total portfolio performance
        total_invested = sum([pos['avg_price'] * pos['quantity'] for pos in portfolio_positions])
        total_current_value = 0
        
        for pos in portfolio_positions:
            try:
                current_price = st.session_state.crypto_api.get_current_price(pos['symbol'].lower())
                if current_price:
                    total_current_value += current_price * pos['quantity']
                else:
                    total_current_value += pos['avg_price'] * pos['quantity']
            except:
                total_current_value += pos['avg_price'] * pos['quantity']
        
        total_pnl = total_current_value - total_invested
        total_pnl_pct = (total_pnl / total_invested * 100) if total_invested > 0 else 0
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Invested", f"${total_invested:.2f}")
        
        with col2:
            st.metric("Current Value", f"${total_current_value:.2f}")
        
        with col3:
            st.metric("Total P&L", f"${total_pnl:.2f}", delta=f"{total_pnl:.2f}")
        
        with col4:
            st.metric("Total Return", f"{total_pnl_pct:+.1f}%", delta=f"{total_pnl_pct:+.1f}%")
    
    # Trading platforms information
    st.header("🏪 Where to Trade Auto-Selected Coins")
    
    with st.expander("Popular Trading Platforms", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🥇 Tier 1 Exchanges (Established Coins)")
            st.markdown("""
            **Binance** - Largest global exchange
            • Low fees, high liquidity
            • Supports most major cryptocurrencies
            • Advanced trading features
            
            **Coinbase Pro** - US-regulated exchange  
            • High security and compliance
            • Good for beginners
            • Bank transfers supported
            
            **Kraken** - European-based exchange
            • Strong security track record
            • Fiat currency support
            • Professional trading tools
            """)
        
        with col2:
            st.subheader("🎲 Tier 2 Exchanges (Shitcoins)")
            st.markdown("""
            **KuCoin** - "The People's Exchange"
            • Lists many small-cap coins
            • Lower listing requirements
            • Good liquidity for new projects
            
            **Gate.io** - Asian exchange
            • Early listing of new tokens
            • Wide variety of trading pairs
            • DeFi and NFT support
            
            **Uniswap** - Decentralized exchange
            • Trade any ERC-20 token
            • No registration required
            • Connect with MetaMask wallet
            """)
        
        st.info("💡 Tip: Start with Tier 1 exchanges for established coins, then explore Tier 2 for shitcoins.")
    
    # Tips for auto-investment
    st.header("💡 Auto-Investment Tips")
    
    with st.expander("Best Practices", expanded=False):
        st.markdown("""
        **Maximize Your Auto-Investment Success:**
        
        1. **Start Small**: Begin with lower investment amounts to test the system
        2. **Monitor Regularly**: Check your portfolio weekly even with auto-investment
        3. **Adjust Risk**: Modify shitcoin allocation based on market conditions
        4. **Set Limits**: Keep maximum positions reasonable for easier management
        5. **Take Profits**: Manually sell positions that have gained 50%+ 
        6. **Rebalance**: Occasionally manual trades to optimize your portfolio
        7. **Market Conditions**: Reduce investment frequency during bear markets
        8. **Cash Reserve**: Always keep some cash available for emergency opportunities
        
        **Risk Management:**
        - Never invest more than you can afford to lose
        - Shitcoins are extremely high risk - limit exposure
        - Diversification is automatic but monitor concentration
        - Set stop-losses manually for large positions
        """)

if __name__ == "__main__":
    show_auto_investor()