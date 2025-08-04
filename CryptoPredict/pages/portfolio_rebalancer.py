import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import json
from utils.portfolio_rebalancer import PortfolioRebalancer

def create_allocation_chart(allocations: dict, title: str):
    """Create a pie chart for portfolio allocations"""
    if not allocations:
        return None
    
    symbols = list(allocations.keys())
    values = [allocations[symbol]['percentage'] if isinstance(allocations[symbol], dict) 
              else allocations[symbol] for symbol in symbols]
    
    colors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4', '#84cc16', '#f97316']
    
    fig = go.Figure(data=[go.Pie(
        labels=symbols,
        values=values,
        hole=0.4,
        marker_colors=colors[:len(symbols)],
        textinfo='label+percent',
        textposition='outside'
    )])
    
    fig.update_layout(
        title=title,
        height=400,
        showlegend=True,
        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.1)
    )
    
    return fig

def create_rebalancing_comparison_chart(current_allocations: dict, target_allocations: dict):
    """Create a comparison chart showing current vs target allocations"""
    symbols = list(set(list(current_allocations.keys()) + list(target_allocations.keys())))
    
    current_values = []
    target_values = []
    
    for symbol in symbols:
        current_pct = current_allocations.get(symbol, {}).get('percentage', 0) if isinstance(current_allocations.get(symbol), dict) else 0
        target_pct = target_allocations.get(symbol, 0)
        
        current_values.append(current_pct)
        target_values.append(target_pct)
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Current',
        x=symbols,
        y=current_values,
        marker_color='#6b7280'
    ))
    
    fig.add_trace(go.Bar(
        name='Target',
        x=symbols,
        y=target_values,
        marker_color='#3b82f6'
    ))
    
    fig.update_layout(
        title='Current vs Target Allocation',
        xaxis_title='Cryptocurrency',
        yaxis_title='Allocation (%)',
        barmode='group',
        height=400
    )
    
    return fig

def show_portfolio_rebalancer():
    """Display portfolio rebalancing interface"""
    
    # Check if user is authenticated
    if not st.session_state.get('portfolio'):
        st.error("Please sign in to use the portfolio rebalancer")
        return
    
    # Hero section
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(139, 92, 246, 0.15) 0%, rgba(59, 130, 246, 0.15) 100%);
        border-radius: 20px;
        padding: 2rem;
        margin: 2rem 0;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.2);
        backdrop-filter: blur(10px);
    ">
        <h1 style="margin: 0 0 1rem 0; color: #1f2937; font-weight: 700; font-size: 2.5rem;">
            ⚖️ Portfolio Rebalancer
        </h1>
        <p style="margin: 0; color: #6b7280; font-size: 1.2rem;">
            One-click portfolio rebalancing with professional strategies
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize rebalancer
    crypto_api = st.session_state.get('crypto_api')
    if not crypto_api:
        from utils.crypto_api import CryptoAPI
        crypto_api = CryptoAPI()
    
    rebalancer = PortfolioRebalancer(st.session_state.portfolio, crypto_api)
    
    # Get current portfolio
    current_portfolio = rebalancer.get_current_portfolio_allocation()
    
    if not current_portfolio['allocations']:
        st.warning("📝 No positions found in your portfolio. Add some investments first to use the rebalancer.")
        return
    
    # Portfolio analysis tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Current Portfolio", "🎯 Rebalancing Strategies", "⚡ One-Click Rebalance", "📈 History"])
    
    with tab1:
        show_current_portfolio_analysis(rebalancer, current_portfolio)
    
    with tab2:
        show_rebalancing_strategies(rebalancer, current_portfolio)
    
    with tab3:
        show_one_click_rebalance(rebalancer, current_portfolio)
    
    with tab4:
        show_rebalancing_history(rebalancer)

def show_current_portfolio_analysis(rebalancer, current_portfolio):
    """Show current portfolio analysis"""
    st.markdown("### 📊 Current Portfolio Analysis")
    
    # Portfolio overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Portfolio Value",
            f"${current_portfolio['total_value']:,.2f}",
            help="Current market value of all positions"
        )
    
    with col2:
        st.metric(
            "Available Cash",
            f"${current_portfolio['cash_balance']:,.2f}",
            help="Cash available for rebalancing"
        )
    
    with col3:
        num_positions = len(current_portfolio['allocations'])
        st.metric(
            "Positions",
            str(num_positions),
            help="Number of different cryptocurrencies held"
        )
    
    with col4:
        total_investment = current_portfolio['total_value'] + current_portfolio['cash_balance']
        invested_percentage = (current_portfolio['total_value'] / total_investment * 100) if total_investment > 0 else 0
        st.metric(
            "Invested %",
            f"{invested_percentage:.1f}%",
            help="Percentage of total funds invested"
        )
    
    # Current allocation chart
    col1, col2 = st.columns(2)
    
    with col1:
        allocation_chart = create_allocation_chart(
            current_portfolio['allocations'],
            "Current Portfolio Allocation"
        )
        if allocation_chart:
            st.plotly_chart(allocation_chart, use_container_width=True)
    
    with col2:
        # Portfolio drift analysis
        drift_analysis = rebalancer.analyze_portfolio_drift()
        
        st.markdown("#### 📈 Portfolio Drift Analysis")
        
        if drift_analysis['needs_rebalancing']:
            st.warning(f"⚠️ {drift_analysis['recommendation']}")
            st.markdown(f"**Total Drift**: {drift_analysis['total_drift']:.1f}%")
        else:
            st.success(f"✅ {drift_analysis['recommendation']}")
            st.markdown(f"**Total Drift**: {drift_analysis['total_drift']:.1f}%")
        
        # Show individual coin drift
        st.markdown("**Individual Asset Drift:**")
        for symbol, drift_data in drift_analysis['drift_analysis'].items():
            drift_color = "🔴" if drift_data['drift'] > 5 else "🟡" if drift_data['drift'] > 2 else "🟢"
            st.markdown(f"{drift_color} **{symbol}**: {drift_data['current']:.1f}% (target: {drift_data['target']:.1f}%)")

def show_rebalancing_strategies(rebalancer, current_portfolio):
    """Show available rebalancing strategies"""
    st.markdown("### 🎯 Rebalancing Strategies")
    
    strategies = rebalancer.get_rebalancing_strategies()
    
    # Strategy selection
    strategy_names = [s['name'] for s in strategies]
    selected_strategy_name = st.selectbox(
        "Choose a rebalancing strategy:",
        strategy_names,
        help="Select from professional investment strategies"
    )
    
    selected_strategy = next(s for s in strategies if s['name'] == selected_strategy_name)
    
    # Display strategy details
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"#### 📋 {selected_strategy['name']}")
        st.markdown(selected_strategy['description'])
        
        # Strategy allocations table
        strategy_df = pd.DataFrame([
            {'Asset': symbol, 'Target %': f"{percentage:.1f}%"}
            for symbol, percentage in selected_strategy['allocations'].items()
        ])
        st.dataframe(strategy_df, use_container_width=True, hide_index=True)
    
    with col2:
        # Target allocation chart
        target_chart = create_allocation_chart(
            selected_strategy['allocations'],
            f"{selected_strategy['name']} Allocation"
        )
        if target_chart:
            st.plotly_chart(target_chart, use_container_width=True)
    
    # Comparison chart
    st.markdown("#### 📊 Current vs Target Comparison")
    comparison_chart = create_rebalancing_comparison_chart(
        current_portfolio['allocations'],
        selected_strategy['allocations']
    )
    st.plotly_chart(comparison_chart, use_container_width=True)
    
    # Calculate rebalancing requirements
    total_investment = st.number_input(
        "Total Investment Amount ($):",
        value=current_portfolio['total_value'] + current_portfolio['cash_balance'],
        min_value=100.0,
        step=100.0,
        help="Total amount to allocate across the strategy"
    )
    
    if st.button("📊 Calculate Rebalancing Trades", type="secondary"):
        rebalancing_plan = rebalancer.calculate_rebalancing_trades(selected_strategy, total_investment)
        
        st.markdown("#### 🔄 Required Trades")
        
        if not rebalancing_plan['trades']:
            st.success("✅ Portfolio is already well balanced! No trades needed.")
        else:
            # Display trades
            trades_df = pd.DataFrame(rebalancing_plan['trades'])
            trades_df['value'] = trades_df['value'].apply(lambda x: f"${x:.2f}")
            trades_df['price'] = trades_df['price'].apply(lambda x: f"${x:.4f}")
            trades_df['quantity'] = trades_df['quantity'].apply(lambda x: f"{x:.6f}")
            
            st.dataframe(trades_df[['action', 'symbol', 'quantity', 'value', 'reason']], 
                        use_container_width=True, hide_index=True)
            
            # Summary
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Cash Needed", f"${rebalancing_plan['cash_needed']:,.2f}")
            with col2:
                st.metric("Cash Generated", f"${rebalancing_plan['cash_generated']:,.2f}")
            with col3:
                net_cash = rebalancing_plan['net_cash_needed']
                st.metric("Net Cash Required", f"${net_cash:,.2f}")
            
            # Feasibility check
            if rebalancing_plan['feasible']:
                st.success("✅ Rebalancing is feasible with current cash balance")
            else:
                shortage = net_cash - current_portfolio['cash_balance']
                st.error(f"❌ Need ${shortage:,.2f} more cash to complete rebalancing")

def show_one_click_rebalance(rebalancer, current_portfolio):
    """Show one-click rebalancing interface"""
    st.markdown("### ⚡ One-Click Rebalancing")
    
    # Quick strategy buttons
    st.markdown("#### 🚀 Quick Rebalance Options")
    
    col1, col2, col3, col4 = st.columns(4)
    
    strategies = rebalancer.get_rebalancing_strategies()
    
    with col1:
        if st.button("📊 Balanced Portfolio", use_container_width=True, type="secondary"):
            execute_quick_rebalance(rebalancer, strategies[0], current_portfolio)
    
    with col2:
        if st.button("🛡️ Conservative", use_container_width=True, type="secondary"):
            execute_quick_rebalance(rebalancer, strategies[1], current_portfolio)
    
    with col3:
        if st.button("🚀 Aggressive Growth", use_container_width=True, type="secondary"):
            execute_quick_rebalance(rebalancer, strategies[2], current_portfolio)
    
    with col4:
        if st.button("🏦 DeFi Focus", use_container_width=True, type="secondary"):
            execute_quick_rebalance(rebalancer, strategies[3], current_portfolio)
    
    st.markdown("---")
    
    # Custom rebalancing
    st.markdown("#### 🎨 Custom Rebalancing")
    
    with st.expander("Create Custom Allocation", expanded=False):
        st.markdown("Define your own target allocations:")
        
        # Dynamic allocation inputs
        available_coins = ['BTC', 'ETH', 'ADA', 'SOL', 'DOT', 'LINK', 'BNB', 'XRP', 'LTC', 'DOGE']
        
        custom_allocations = {}
        total_allocation = 0
        
        num_coins = st.slider("Number of coins to include:", 2, 8, 5)
        
        for i in range(num_coins):
            col1, col2 = st.columns(2)
            with col1:
                coin = st.selectbox(f"Coin {i+1}:", available_coins, key=f"coin_{i}")
            with col2:
                allocation = st.number_input(f"Allocation %:", 0.0, 100.0, 20.0, key=f"alloc_{i}")
            
            if coin and allocation > 0:
                custom_allocations[coin] = allocation
                total_allocation += allocation
        
        st.markdown(f"**Total Allocation: {total_allocation:.1f}%**")
        
        if abs(total_allocation - 100.0) > 0.1:
            st.warning("⚠️ Total allocation must equal 100%")
        elif st.button("🎯 Execute Custom Rebalancing", type="primary"):
            try:
                custom_strategy = rebalancer.create_custom_strategy(custom_allocations)
                execute_quick_rebalance(rebalancer, custom_strategy, current_portfolio)
            except Exception as e:
                st.error(f"Error creating custom strategy: {str(e)}")

def execute_quick_rebalance(rebalancer, strategy, current_portfolio):
    """Execute a quick rebalancing operation"""
    try:
        # Calculate total investment (current portfolio + cash)
        total_investment = current_portfolio['total_value'] + current_portfolio['cash_balance']
        
        # Calculate rebalancing plan
        rebalancing_plan = rebalancer.calculate_rebalancing_trades(strategy, total_investment)
        
        if not rebalancing_plan['trades']:
            st.success(f"✅ Portfolio already matches {strategy['name']} strategy!")
            return
        
        # Show confirmation dialog
        st.markdown(f"#### 🔄 Execute {strategy['name']} Rebalancing")
        
        # Show trades summary
        num_trades = len(rebalancing_plan['trades'])
        cash_needed = rebalancing_plan['net_cash_needed']
        
        if rebalancing_plan['feasible']:
            st.info(f"📋 Ready to execute {num_trades} trades with net cash requirement: ${cash_needed:,.2f}")
            
            # Confirmation checkbox
            confirm = st.checkbox(f"I confirm I want to rebalance my portfolio to {strategy['name']} strategy")
            
            if confirm and st.button(f"⚡ Execute {strategy['name']} Rebalancing", type="primary"):
                # Execute rebalancing
                with st.spinner("Executing rebalancing trades..."):
                    result = rebalancer.execute_rebalancing(rebalancing_plan)
                
                # Save to history
                rebalancer.save_rebalancing_history(result)
                
                # Show results
                if result['success']:
                    st.success(f"✅ Successfully rebalanced portfolio! Executed {result['total_trades']} trades.")
                    st.balloons()
                    
                    # Show executed trades
                    if result['executed_trades']:
                        trades_df = pd.DataFrame(result['executed_trades'])
                        st.markdown("**Executed Trades:**")
                        st.dataframe(trades_df[['action', 'symbol', 'quantity', 'value']], 
                                   use_container_width=True, hide_index=True)
                    
                    # Refresh the page to show updated portfolio
                    st.rerun()
                else:
                    st.error("❌ Rebalancing failed!")
                    if result['failed_trades']:
                        st.markdown("**Failed Trades:**")
                        for trade in result['failed_trades']:
                            st.error(f"- {trade['action']} {trade['symbol']}: {trade.get('error', 'Unknown error')}")
        else:
            shortage = cash_needed - current_portfolio['cash_balance']
            st.error(f"❌ Insufficient funds! Need ${shortage:,.2f} more cash to complete rebalancing.")
            
    except Exception as e:
        st.error(f"Error executing rebalancing: {str(e)}")

def show_rebalancing_history(rebalancer):
    """Show rebalancing history"""
    st.markdown("### 📈 Rebalancing History")
    
    history = rebalancer.get_rebalancing_history()
    
    if not history:
        st.info("📝 No rebalancing history yet. Execute your first rebalancing to see history here.")
        return
    
    # Display history
    for i, record in enumerate(reversed(history)):
        with st.expander(
            f"🔄 {record['strategy']} - {record['timestamp'][:10]} "
            f"({'✅ Success' if record['success'] else '❌ Failed'})",
            expanded=i == 0
        ):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"**Strategy:** {record['strategy']}")
                st.markdown(f"**Date:** {record['timestamp'][:19]}")
            
            with col2:
                st.markdown(f"**Trades Executed:** {record['trades_executed']}")
                st.markdown(f"**Status:** {'✅ Success' if record['success'] else '❌ Failed'}")
            
            with col3:
                if record['executed_trades']:
                    total_value = sum(trade.get('value', 0) for trade in record['executed_trades'])
                    st.markdown(f"**Total Value:** ${total_value:,.2f}")
            
            # Show trade details
            if record['executed_trades']:
                st.markdown("**Executed Trades:**")
                trades_data = []
                for trade in record['executed_trades']:
                    trades_data.append({
                        'Action': trade.get('action', ''),
                        'Symbol': trade.get('symbol', ''),
                        'Quantity': f"{trade.get('quantity', 0):.6f}",
                        'Value': f"${trade.get('value', 0):.2f}"
                    })
                
                if trades_data:
                    st.dataframe(pd.DataFrame(trades_data), use_container_width=True, hide_index=True)
            
            if record['failed_trades']:
                st.markdown("**Failed Trades:**")
                for trade in record['failed_trades']:
                    st.error(f"- {trade.get('action', '')} {trade.get('symbol', '')}: {trade.get('error', 'Unknown error')}")
    
    # Clear history option
    st.markdown("---")
    if st.button("🗑️ Clear Rebalancing History", type="secondary"):
        if st.session_state.get('confirm_clear_history'):
            # Actually clear the history
            try:
                if hasattr(rebalancer.portfolio, 'username') and rebalancer.portfolio.username:
                    from utils.auth import AuthManager
                    auth_manager = AuthManager()
                    user_dir = auth_manager.get_user_data_path(rebalancer.portfolio.username)
                    history_file = f"{user_dir}/rebalancing_history.json"
                    
                    with open(history_file, 'w') as f:
                        json.dump([], f)
                    
                    st.success("✅ Rebalancing history cleared!")
                    st.session_state.confirm_clear_history = False
                    st.rerun()
            except Exception as e:
                st.error(f"Error clearing history: {str(e)}")
        else:
            st.session_state.confirm_clear_history = True
            st.warning("⚠️ Click again to confirm clearing all rebalancing history")
    else:
        st.session_state.confirm_clear_history = False