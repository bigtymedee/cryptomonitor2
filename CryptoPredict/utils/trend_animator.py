import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import time
from typing import Dict, List, Optional
import streamlit as st

class PersonalizedTrendAnimator:
    """Creates personalized animated visualizations of investment trends"""
    
    def __init__(self, crypto_api, portfolio, investment_analyzer):
        self.crypto_api = crypto_api
        self.portfolio = portfolio
        self.investment_analyzer = investment_analyzer
        self.animation_speed = 500  # milliseconds between frames
        
    def create_portfolio_growth_animation(self, days_back: int = 30) -> go.Figure:
        """Create animated chart showing portfolio value growth over time"""
        # Get portfolio positions
        manual_positions = self.portfolio.get_manual_positions()
        ai_positions = self.portfolio.get_ai_positions()
        positions = manual_positions + ai_positions
        if not positions:
            return self._create_empty_animation("No portfolio positions to animate")
        
        # Generate historical portfolio values
        dates = pd.date_range(
            start=datetime.now() - timedelta(days=days_back),
            end=datetime.now(),
            freq='D'
        )
        
        portfolio_data = []
        for date in dates:
            daily_value = self._calculate_portfolio_value_for_date(positions, date)
            portfolio_data.append({
                'date': date,
                'total_value': daily_value['total'],
                'manual_value': daily_value['manual'],
                'ai_value': daily_value['ai'],
                'cash_balance': daily_value['cash']
            })
        
        df = pd.DataFrame(portfolio_data)
        
        # Create animated line chart
        fig = go.Figure()
        
        # Add traces for different portfolio components
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['total_value'],
            mode='lines+markers',
            name='Total Portfolio',
            line=dict(color='#00D4AA', width=3),
            marker=dict(size=8, symbol='circle')
        ))
        
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['manual_value'],
            mode='lines+markers',
            name='My Manual Picks',
            line=dict(color='#FF6B6B', width=2),
            marker=dict(size=6, symbol='diamond')
        ))
        
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['ai_value'],
            mode='lines+markers',
            name='AI Recommendations',
            line=dict(color='#4ECDC4', width=2),
            marker=dict(size=6, symbol='star')
        ))
        
        # Style the chart
        fig.update_layout(
            title={
                'text': f'📈 Your Portfolio Growth Journey ({days_back} Days)',
                'x': 0.5,
                'font': {'size': 20, 'color': '#2E3440'}
            },
            xaxis_title='Date',
            yaxis_title='Portfolio Value ($)',
            template='plotly_white',
            hovermode='x unified',
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),
            height=500
        )
        
        # Add animation frames
        frames = []
        for i in range(1, len(df) + 1):
            frame_data = df.iloc[:i]
            frame = go.Frame(
                data=[
                    go.Scatter(x=frame_data['date'], y=frame_data['total_value']),
                    go.Scatter(x=frame_data['date'], y=frame_data['manual_value']),
                    go.Scatter(x=frame_data['date'], y=frame_data['ai_value'])
                ],
                name=str(i)
            )
            frames.append(frame)
        
        fig.frames = frames
        
        # Add play button
        fig.update_layout(
            updatemenus=[dict(
                type="buttons",
                buttons=[dict(
                    label="▶ Play Animation",
                    method="animate",
                    args=[None, {"frame": {"duration": self.animation_speed, "redraw": True},
                                "fromcurrent": True, "transition": {"duration": 200}}]
                )]
            )]
        )
        
        return fig
    
    def create_opportunity_bubble_animation(self) -> go.Figure:
        """Create animated bubble chart showing investment opportunities over time"""
        # Get current opportunities
        try:
            top_performers = self.investment_analyzer.analyze_top_performers()
            shitcoins = self.investment_analyzer.analyze_shitcoins()
        except:
            return self._create_empty_animation("Unable to fetch investment opportunities")
        
        # Combine and prepare data
        all_opportunities = []
        
        # Add top performers
        if not top_performers.empty:
            for _, coin in top_performers.head(10).iterrows():
                all_opportunities.append({
                    'name': coin['name'],
                    'symbol': coin['symbol'],
                    'score': coin.get('investment_score', 5.0),
                    'market_cap': coin.get('market_cap', 1000000),
                    'price_change': coin.get('price_change_percentage_24h', 0),
                    'category': 'Top Performer',
                    'color': '#00D4AA'
                })
        
        # Add promising shitcoins
        if not shitcoins.empty:
            for _, coin in shitcoins.head(10).iterrows():
                all_opportunities.append({
                    'name': coin['name'],
                    'symbol': coin['symbol'],
                    'score': coin.get('investment_score', 3.0),
                    'market_cap': coin.get('market_cap', 100000),
                    'price_change': coin.get('price_change_percentage_24h', 0),
                    'category': 'High Potential',
                    'color': '#FF6B6B'
                })
        
        if not all_opportunities:
            return self._create_empty_animation("No investment opportunities available")
        
        df = pd.DataFrame(all_opportunities)
        
        # Create bubble chart
        fig = px.scatter(
            df,
            x='score',
            y='price_change',
            size='market_cap',
            color='category',
            hover_name='name',
            hover_data=['symbol', 'score', 'market_cap'],
            title='🎯 Personalized Investment Opportunities Map',
            labels={
                'score': 'Investment Score (1-10)',
                'price_change': '24h Price Change (%)',
                'market_cap': 'Market Cap'
            },
            color_discrete_map={
                'Top Performer': '#00D4AA',
                'High Potential': '#FF6B6B'
            }
        )
        
        # Enhance styling
        fig.update_traces(
            marker=dict(
                opacity=0.7,
                line=dict(width=2, color='white')
            )
        )
        
        fig.update_layout(
            template='plotly_white',
            height=600,
            title_font_size=20,
            title_x=0.5,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        
        # Add quadrant lines for better interpretation
        fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
        fig.add_vline(x=5, line_dash="dash", line_color="gray", opacity=0.5)
        
        # Add annotations for quadrants
        fig.add_annotation(x=7.5, y=15, text="🚀 High Score<br>+ Gains", showarrow=False, font=dict(size=12, color="green"))
        fig.add_annotation(x=2.5, y=15, text="⚠️ Low Score<br>+ Gains", showarrow=False, font=dict(size=12, color="orange"))
        fig.add_annotation(x=7.5, y=-15, text="🎯 High Score<br>- Dip Opportunity", showarrow=False, font=dict(size=12, color="blue"))
        fig.add_annotation(x=2.5, y=-15, text="❌ Avoid Zone", showarrow=False, font=dict(size=12, color="red"))
        
        return fig
    
    def create_performance_race_animation(self) -> go.Figure:
        """Create animated bar race showing top performing coins"""
        # Get user's current positions
        manual_positions = self.portfolio.get_manual_positions()
        ai_positions = self.portfolio.get_ai_positions()
        positions = manual_positions + ai_positions
        if not positions:
            return self._create_empty_animation("No positions to compare")
        
        # Generate performance data over time
        performance_data = []
        dates = pd.date_range(
            start=datetime.now() - timedelta(days=7),
            end=datetime.now(),
            freq='D'
        )
        
        for date in dates:
            for position in positions[:10]:  # Top 10 positions
                symbol = position['symbol']
                # Simulate performance changes (in real app, would fetch historical data)
                base_performance = position.get('total_return_percentage', 0)
                daily_variation = np.random.normal(0, 2)  # Random daily variation
                performance = base_performance + daily_variation
                
                performance_data.append({
                    'date': date,
                    'symbol': symbol,
                    'performance': performance,
                    'portfolio_type': position.get('portfolio_type', 'manual')
                })
        
        df = pd.DataFrame(performance_data)
        
        if df.empty:
            return self._create_empty_animation("No performance data available")
        
        # Create animated bar chart
        fig = px.bar(
            df,
            x='performance',
            y='symbol',
            color='portfolio_type',
            animation_frame='date',
            title='🏁 Your Coins Performance Race',
            labels={
                'performance': 'Performance (%)',
                'symbol': 'Coin Symbol',
                'portfolio_type': 'Portfolio Type'
            },
            color_discrete_map={
                'manual': '#FF6B6B',
                'ai': '#4ECDC4'
            }
        )
        
        fig.update_layout(
            template='plotly_white',
            height=600,
            title_font_size=20,
            title_x=0.5,
            xaxis_title='Performance (%)',
            yaxis_title='Your Coins'
        )
        
        return fig
    
    def create_allocation_pie_animation(self) -> go.Figure:
        """Create animated pie chart showing portfolio allocation changes"""
        portfolio_summary = self.portfolio.get_portfolio_summary()
        manual_positions = self.portfolio.get_manual_positions()
        ai_positions = self.portfolio.get_ai_positions()
        positions = manual_positions + ai_positions
        
        if not positions:
            return self._create_empty_animation("No positions to show allocation")
        
        # Prepare data for pie chart
        allocation_data = []
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8', '#F7DC6F']
        
        for i, position in enumerate(positions[:8]):  # Top 8 positions
            allocation_data.append({
                'symbol': position['symbol'],
                'value': position['current_value'],
                'percentage': (position['current_value'] / portfolio_summary['total_value']) * 100,
                'color': colors[i % len(colors)]
            })
        
        # Add cash if significant
        cash_percentage = (portfolio_summary['cash_balance'] / portfolio_summary['total_value']) * 100
        if cash_percentage > 1:
            allocation_data.append({
                'symbol': 'Cash',
                'value': portfolio_summary['cash_balance'],
                'percentage': cash_percentage,
                'color': '#BDC3C7'
            })
        
        df = pd.DataFrame(allocation_data)
        
        # Create pie chart
        fig = go.Figure(data=[go.Pie(
            labels=df['symbol'],
            values=df['percentage'],
            hole=0.4,
            marker=dict(colors=df['color'], line=dict(color='white', width=2)),
            textinfo='label+percent',
            textposition='outside',
            hovertemplate='<b>%{label}</b><br>Value: $%{value:.2f}<br>Percentage: %{percent}<extra></extra>'
        )])
        
        fig.update_layout(
            title={
                'text': '🥧 Your Portfolio Allocation',
                'x': 0.5,
                'font': {'size': 20, 'color': '#2E3440'}
            },
            template='plotly_white',
            height=500,
            showlegend=True,
            legend=dict(
                orientation="v",
                yanchor="middle",
                y=0.5,
                xanchor="left",
                x=1.05
            )
        )
        
        return fig
    
    def _calculate_portfolio_value_for_date(self, positions: List[Dict], date: datetime) -> Dict:
        """Calculate portfolio value for a specific date (simulated)"""
        total_manual = 0
        total_ai = 0
        
        # Get combined positions
        manual_positions = self.portfolio.get_manual_positions()
        ai_positions = self.portfolio.get_ai_positions()
        all_positions = manual_positions + ai_positions
        
        for position in all_positions:
            # Simulate price changes over time
            days_diff = (datetime.now() - date).days
            price_variation = np.random.normal(0, 0.02 * days_diff)  # 2% daily volatility
            current_value = position.get('current_value', position.get('quantity', 0) * position.get('average_price', 0))
            simulated_value = current_value * (1 + price_variation)
            
            if position.get('portfolio_type') == 'ai' or position in ai_positions:
                total_ai += simulated_value
            else:
                total_manual += simulated_value
        
        cash_balance = self.portfolio.get_portfolio_summary()['cash_balance']
        
        return {
            'total': total_manual + total_ai + cash_balance,
            'manual': total_manual,
            'ai': total_ai,
            'cash': cash_balance
        }
    
    def _create_empty_animation(self, message: str) -> go.Figure:
        """Create empty figure with message"""
        fig = go.Figure()
        fig.add_annotation(
            x=0.5, y=0.5,
            text=f"📊 {message}",
            showarrow=False,
            font=dict(size=16, color="gray"),
            xref="paper", yref="paper"
        )
        fig.update_layout(
            template='plotly_white',
            height=400,
            xaxis=dict(visible=False),
            yaxis=dict(visible=False)
        )
        return fig
    
    def create_trend_summary_metrics(self) -> Dict:
        """Create summary metrics for trend analysis"""
        portfolio_summary = self.portfolio.get_portfolio_summary()
        manual_pos = self.portfolio.get_manual_positions()
        ai_pos = self.portfolio.get_ai_positions()
        positions = manual_pos + ai_pos
        
        # Calculate trend metrics
        total_positions = len(positions)
        manual_positions = len(manual_pos)
        ai_positions = len(ai_pos)
        
        avg_performance = np.mean([p.get('total_return_percentage', 0) for p in positions]) if positions else 0
        best_performer = max(positions, key=lambda x: x.get('total_return_percentage', 0)) if positions else None
        worst_performer = min(positions, key=lambda x: x.get('total_return_percentage', 0)) if positions else None
        
        return {
            'total_value': portfolio_summary['total_value'],
            'total_return': portfolio_summary.get('total_return_percentage', 0),
            'total_positions': total_positions,
            'manual_positions': manual_positions,
            'ai_positions': ai_positions,
            'avg_performance': avg_performance,
            'best_performer': best_performer,
            'worst_performer': worst_performer,
            'cash_percentage': (portfolio_summary['cash_balance'] / portfolio_summary['total_value']) * 100
        }