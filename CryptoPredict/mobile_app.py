import os
import threading
import time
from datetime import datetime
from typing import Dict, List

from kivy.app import App
from kivy.clock import Clock, mainthread
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.metrics import dp
from kivy.animation import Animation
from kivy.graphics import Color, RoundedRectangle
from kivy.utils import get_color_from_hex

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDIconButton, MDFlatButton, MDFloatingActionButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.selectioncontrol import MDSwitch, MDCheckbox
from kivymd.uix.card import MDCard
from kivymd.uix.list import MDList, OneLineListItem, TwoLineListItem, ThreeLineListItem, OneLineAvatarIconListItem
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.navigationdrawer import MDNavigationLayout, MDNavigationDrawer
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.dialog import MDDialog
from kivymd.uix.snackbar import Snackbar
from kivymd.uix.bottomnavigation import MDBottomNavigation, MDBottomNavigationItem
from kivymd.uix.chip import MDChip
from kivymd.uix.slider import MDSlider
from kivymd.uix.expansionpanel import MDExpansionPanel, MDExpansionPanelOneLine
from kivymd.uix.tab import MDTabs, MDTabsBase
from kivymd.uix.floatlayout import MDFloatLayout
from kivymd.icon_definitions import md_icons

# Import our existing utility classes
from utils.crypto_api import CryptoAPI
from utils.technical_analysis import TechnicalAnalysis
from utils.portfolio import Portfolio
from utils.alerts import AlertSystem
from utils.investment_analyzer import InvestmentAnalyzer
from utils.auto_investor import AutoInvestor


class DashboardScreen(MDScreen):
    def __init__(self, app_instance, **kwargs):
        super().__init__(**kwargs)
        self.app_instance = app_instance
        self.name = 'dashboard'
        self.crypto_api = app_instance.crypto_api
        self.ta = app_instance.ta
        
        # Main layout with floating action button
        main_layout = MDFloatLayout()
        
        # Content layout
        content_layout = MDBoxLayout(orientation='vertical')
        
        # Modern header with trendy gradient
        header = MDCard(
            MDBoxLayout(
                MDLabel(
                    text="💰 Crypto Monitor", 
                    theme_text_color="Custom",
                    text_color=(0.97, 0.98, 0.99, 1),  # --text-primary
                    font_style="H5",
                    halign="left",
                    font_name="Inter"
                ),
                MDIconButton(
                    icon="refresh",
                    theme_icon_color="Custom",
                    icon_color=(0.39, 0.4, 0.95, 1),  # --secondary-color
                    on_release=self.refresh_data
                ),
                orientation='horizontal',
                padding=dp(20),
                spacing=dp(10)
            ),
            size_hint_y=None,
            height=dp(90),
            md_bg_color=(0.06, 0.09, 0.16, 1),  # --primary-color
            radius=[0, 0, 24, 24],
            elevation=8,
            shadow_color=(0.39, 0.4, 0.95, 0.3)
        )
        content_layout.add_widget(header)
        
        # Scrollable content
        scroll = MDScrollView()
        content = MDBoxLayout(orientation='vertical', adaptive_height=True, spacing=dp(15), padding=dp(15))
        
        # Quick stats cards
        self.stats_container = MDBoxLayout(orientation='vertical', adaptive_height=True, spacing=dp(10))
        content.add_widget(self.stats_container)
        
        # Market sentiment indicator with modern styling
        self.sentiment_card = MDCard(
            MDBoxLayout(
                MDLabel(
                    text="📊 Market Sentiment", 
                    theme_text_color="Custom",
                    text_color=(0.97, 0.98, 0.99, 1),  # --text-primary
                    font_style="H6"
                ),
                MDLabel(
                    text="Loading...", 
                    theme_text_color="Custom",
                    text_color=(0.8, 0.82, 0.89, 1),  # --text-secondary
                    size_hint_y=None, 
                    height=dp(30)
                ),
                orientation='vertical',
                padding=dp(20),
                spacing=dp(8)
            ),
            size_hint_y=None,
            height=dp(110),
            elevation=8,
            radius=[16],
            md_bg_color=(0.1, 0.16, 0.24, 0.9),  # Glass effect
            shadow_color=(0.39, 0.4, 0.95, 0.2)
        )
        content.add_widget(self.sentiment_card)
        
        # Top movers section
        content.add_widget(MDLabel(
            text="🚀 Top Movers", 
            theme_text_color="Primary", 
            font_style="H6",
            size_hint_y=None, 
            height=dp(40)
        ))
        
        self.movers_list = MDList()
        content.add_widget(self.movers_list)
        
        # Your watchlist
        content.add_widget(MDLabel(
            text="⭐ Your Watchlist", 
            theme_text_color="Primary", 
            font_style="H6",
            size_hint_y=None, 
            height=dp(40)
        ))
        
        self.watchlist = MDList()
        content.add_widget(self.watchlist)
        
        scroll.add_widget(content)
        content_layout.add_widget(scroll)
        main_layout.add_widget(content_layout)
        
        # Floating action button for quick actions
        fab = MDFloatingActionButton(
            icon="plus",
            pos_hint={"center_x": 0.9, "center_y": 0.1},
            on_release=self.show_quick_actions
        )
        main_layout.add_widget(fab)
        
        self.add_widget(main_layout)
        
        # Load initial data
        Clock.schedule_once(lambda dt: self.load_market_data(), 1)
    
    def show_quick_actions(self, instance):
        """Show quick actions dialog"""
        content = MDBoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=None, height=dp(200))
        
        actions = [
            ("📈 Add to Watchlist", self.add_to_watchlist),
            ("🔔 Create Alert", self.create_alert),
            ("💰 Auto-Invest", self.trigger_auto_invest),
            ("📊 View Analysis", self.view_analysis)
        ]
        
        for text, callback in actions:
            btn = MDRaisedButton(
                text=text,
                size_hint_y=None,
                height=dp(40),
                on_release=lambda x, cb=callback: self.close_dialog_and_execute(cb)
            )
            content.add_widget(btn)
        
        self.quick_actions_dialog = MDDialog(
            title="Quick Actions",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(text="CANCEL", on_release=self.close_quick_actions)
            ]
        )
        self.quick_actions_dialog.open()
    
    def close_dialog_and_execute(self, callback):
        """Close dialog and execute callback"""
        self.quick_actions_dialog.dismiss()
        callback()
    
    def close_quick_actions(self, instance):
        """Close quick actions dialog"""
        self.quick_actions_dialog.dismiss()
    
    def add_to_watchlist(self):
        """Add coin to watchlist"""
        Snackbar(text="Feature coming soon! 🚀").open()
    
    def create_alert(self):
        """Create price alert"""
        self.app_instance.screen_manager.current = 'alerts'
    
    def trigger_auto_invest(self):
        """Trigger auto-investment"""
        self.app_instance.screen_manager.current = 'portfolio'
    
    def view_analysis(self):
        """View technical analysis"""
        self.app_instance.screen_manager.current = 'technical_analysis'
    
    def refresh_data(self):
        """Refresh market data with visual feedback"""
        # Add loading animation
        self.sentiment_card.children[0].children[1].text = "🔄 Refreshing..."
        self.load_market_data()
        Snackbar(text="🔄 Updating market data...").open()
    
    def load_market_data(self):
        """Load and display market data"""
        def fetch_data():
            try:
                # Get selected coins from app instance
                selected_coins = getattr(self.app_instance, 'selected_coins', ['bitcoin', 'ethereum', 'cardano'])
                market_data = self.crypto_api.get_market_data(selected_coins)
                
                if not market_data.empty:
                    Clock.schedule_once(lambda dt: self.update_ui(market_data), 0)
                else:
                    Clock.schedule_once(lambda dt: self.show_error("No market data available"), 0)
            except Exception as e:
                Clock.schedule_once(lambda dt: self.show_error(f"Error: {str(e)}"), 0)
        
        # Run in background thread
        threading.Thread(target=fetch_data, daemon=True).start()
    
    @mainthread
    def update_ui(self, market_data):
        """Update UI with modern card design"""
        # Clear existing lists
        self.stats_container.clear_widgets()
        self.movers_list.clear_widgets()
        self.watchlist.clear_widgets()
        
        # Calculate overview metrics
        total_market_cap = market_data['market_cap'].sum()
        avg_change = market_data['price_change_percentage_24h'].mean()
        positive_count = len(market_data[market_data['price_change_percentage_24h'] > 0])
        total_count = len(market_data)
        
        # Quick stats cards in horizontal scroll
        stats_scroll = MDScrollView(
            MDBoxLayout(
                orientation='horizontal',
                spacing=dp(10),
                size_hint_x=None,
                width=dp(800)
            ),
            size_hint_y=None,
            height=dp(120)
        )
        
        stats_data = [
            ("💰", "Market Cap", f"${total_market_cap/1e9:.1f}B", (0.2, 0.6, 1, 1)),
            ("📊", "Avg Change", f"{avg_change:.2f}%", (0, 0.8, 0, 1) if avg_change > 0 else (0.8, 0, 0, 1)),
            ("📈", "Gainers", f"{positive_count}/{total_count}", (0.1, 0.7, 0.1, 1)),
            ("🎯", "Volume", f"${market_data['total_volume'].sum()/1e9:.1f}B", (0.6, 0.2, 0.8, 1))
        ]
        
        for icon, title, value, color in stats_data:
            stat_card = MDCard(
                MDBoxLayout(
                    MDLabel(text=icon, font_size="24sp", size_hint_y=None, height=dp(30)),
                    MDLabel(text=title, theme_text_color="Secondary", font_size="12sp"),
                    MDLabel(text=value, theme_text_color="Custom", text_color=color, font_style="H6"),
                    orientation='vertical',
                    padding=dp(15),
                    spacing=dp(2)
                ),
                size_hint_x=None,
                width=dp(120),
                height=dp(100),
                elevation=4,
                radius=[15],
                md_bg_color=(0.98, 0.98, 0.98, 1)
            )
            stats_scroll.children[0].add_widget(stat_card)
        
        self.stats_container.add_widget(stats_scroll)
        
        # Update sentiment
        sentiment = "🐂 Bullish" if positive_count > total_count/2 else "🐻 Bearish"
        sentiment_color = (0, 0.8, 0, 1) if positive_count > total_count/2 else (0.8, 0, 0, 1)
        self.sentiment_card.children[0].children[1].text = sentiment
        self.sentiment_card.children[0].children[1].theme_text_color = "Custom"
        self.sentiment_card.children[0].children[1].text_color = sentiment_color
        
        # Sort coins by performance for top movers
        top_movers = market_data.nlargest(5, 'price_change_percentage_24h')
        
        for _, coin in top_movers.iterrows():
            try:
                # Get signal with emoji
                signal = self.get_quick_signal(coin)
                signal_emoji = {"BUY": "🟢", "SELL": "🔴", "HOLD": "🟡"}.get(signal, "⚪")
                
                # Modern coin card
                coin_card = MDCard(
                    MDBoxLayout(
                        # Left side - coin info
                        MDBoxLayout(
                            MDLabel(
                                text=f"{coin['name']} ({coin['symbol'].upper()})",
                                theme_text_color="Primary",
                                font_style="Subtitle1",
                                size_hint_y=None,
                                height=dp(25)
                            ),
                            MDLabel(
                                text=f"${coin['current_price']:.4f}",
                                theme_text_color="Secondary",
                                font_size="14sp"
                            ),
                            orientation='vertical',
                            size_hint_x=0.6
                        ),
                        # Right side - performance
                        MDBoxLayout(
                            MDLabel(
                                text=f"{coin['price_change_percentage_24h']:+.2f}%",
                                theme_text_color="Custom",
                                text_color=(0, 0.8, 0, 1) if coin['price_change_percentage_24h'] > 0 else (0.8, 0, 0, 1),
                                font_style="H6",
                                halign="right"
                            ),
                            MDLabel(
                                text=f"{signal_emoji} {signal}",
                                theme_text_color="Secondary",
                                font_size="12sp",
                                halign="right"
                            ),
                            orientation='vertical',
                            size_hint_x=0.4
                        ),
                        orientation='horizontal',
                        padding=dp(15),
                        spacing=dp(10)
                    ),
                    size_hint_y=None,
                    height=dp(80),
                    elevation=2,
                    radius=[12],
                    on_release=lambda x, coin_id=coin['id']: self.show_coin_details(coin_id)
                )
                self.movers_list.add_widget(coin_card)
                
            except Exception as e:
                print(f"Error processing coin {coin.get('name', 'Unknown')}: {e}")
        
        # Add sample watchlist items (user's favorites)
        watchlist_coins = ['bitcoin', 'ethereum', 'cardano']
        watchlist_data = market_data[market_data['id'].isin(watchlist_coins)]
        
        for _, coin in watchlist_data.iterrows():
            watchlist_item = OneLineAvatarIconListItem(
                text=f"{coin['name']} - ${coin['current_price']:.2f} ({coin['price_change_percentage_24h']:+.1f}%)",
                on_release=lambda x, coin_id=coin['id']: self.show_coin_details(coin_id)
            )
            self.watchlist.add_widget(watchlist_item)
    
    def get_quick_signal(self, coin):
        """Generate a quick trading signal based on price action"""
        try:
            change_24h = coin['price_change_percentage_24h']
            
            if change_24h < -5:
                return "BUY"  # Potential oversold
            elif change_24h > 5:
                return "SELL"  # Potential overbought
            else:
                return "HOLD"
        except:
            return "HOLD"
    
    def show_coin_details(self, coin_id):
        """Show detailed information for a specific coin"""
        # Switch to technical analysis screen with this coin
        self.app_instance.selected_coin = coin_id
        self.app_instance.screen_manager.current = 'technical_analysis'
    
    @mainthread
    def show_error(self, message):
        """Show error message"""
        Snackbar(text=message).open()


class TechnicalAnalysisScreen(MDScreen):
    def __init__(self, app_instance, **kwargs):
        super().__init__(**kwargs)
        self.app_instance = app_instance
        self.name = 'technical_analysis'
        self.crypto_api = app_instance.crypto_api
        self.ta = app_instance.ta
        
        # Main layout
        main_layout = MDBoxLayout(orientation='vertical')
        
        # Top app bar
        toolbar = MDTopAppBar(
            title="Technical Analysis",
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
            right_action_items=[["refresh", lambda x: self.refresh_analysis()]]
        )
        main_layout.add_widget(toolbar)
        
        # Coin selector
        selector_layout = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(60), padding=dp(10))
        selector_layout.add_widget(MDLabel(text="Coin:", size_hint_x=None, width=dp(60)))
        
        self.coin_spinner = Spinner(
            text='Select Coin',
            values=['bitcoin', 'ethereum', 'cardano', 'solana', 'chainlink'],
            size_hint_x=0.7
        )
        self.coin_spinner.bind(text=self.on_coin_selected)
        selector_layout.add_widget(self.coin_spinner)
        
        self.analyze_button = MDRaisedButton(
            text="Analyze",
            size_hint_x=0.3,
            on_release=self.perform_analysis
        )
        selector_layout.add_widget(self.analyze_button)
        
        main_layout.add_widget(selector_layout)
        
        # Scrollable content for analysis results
        scroll = MDScrollView()
        self.content = MDBoxLayout(orientation='vertical', adaptive_height=True, spacing=dp(10), padding=dp(10))
        
        # Placeholder content
        self.content.add_widget(MDLabel(
            text="Select a cryptocurrency and tap 'Analyze' to view technical indicators",
            theme_text_color="Secondary",
            halign="center"
        ))
        
        scroll.add_widget(self.content)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
    
    def go_back(self):
        """Go back to dashboard"""
        self.app_instance.screen_manager.current = 'dashboard'
    
    def on_coin_selected(self, spinner, text):
        """Handle coin selection"""
        self.app_instance.selected_coin = text
    
    def refresh_analysis(self):
        """Refresh technical analysis"""
        if hasattr(self.app_instance, 'selected_coin'):
            self.perform_analysis()
        else:
            Snackbar(text="Please select a coin first").open()
    
    def perform_analysis(self, *args):
        """Perform technical analysis"""
        selected_coin = getattr(self.app_instance, 'selected_coin', self.coin_spinner.text)
        
        if selected_coin == 'Select Coin':
            Snackbar(text="Please select a cryptocurrency").open()
            return
        
        def fetch_analysis():
            try:
                # Get historical data
                historical_data = self.crypto_api.get_historical_data(selected_coin, days=30)
                
                if historical_data.empty:
                    Clock.schedule_once(lambda dt: self.show_error("No historical data available"), 0)
                    return
                
                # Calculate indicators
                indicators = self.ta.calculate_indicators(historical_data)
                signals = self.ta.generate_signals(historical_data)
                
                # Get current market data
                current_data = self.crypto_api.get_market_data([selected_coin])
                
                Clock.schedule_once(lambda dt: self.update_analysis_ui(current_data, indicators, signals), 0)
                
            except Exception as e:
                Clock.schedule_once(lambda dt: self.show_error(f"Analysis error: {str(e)}"), 0)
        
        # Show loading message
        self.content.clear_widgets()
        self.content.add_widget(MDLabel(text="Analyzing... Please wait", theme_text_color="Primary", halign="center"))
        
        # Run analysis in background
        threading.Thread(target=fetch_analysis, daemon=True).start()
    
    @mainthread
    def update_analysis_ui(self, current_data, indicators, signals):
        """Update UI with analysis results"""
        self.content.clear_widgets()
        
        if current_data.empty or indicators.empty:
            self.content.add_widget(MDLabel(text="Analysis failed - insufficient data", theme_text_color="Error"))
            return
        
        coin_info = current_data.iloc[0]
        latest_indicators = indicators.iloc[-1] if not indicators.empty else None
        latest_signal = signals.iloc[-1] if not signals.empty else None
        
        # Coin info card
        info_card = MDCard(
            MDBoxLayout(
                MDLabel(text=f"{coin_info['name']} ({coin_info['symbol'].upper()})", 
                       theme_text_color="Primary", font_style="H5"),
                MDLabel(text=f"${coin_info['current_price']:.4f}", 
                       theme_text_color="Primary", font_style="H4"),
                MDLabel(text=f"24h Change: {coin_info['price_change_percentage_24h']:.2f}%",
                       theme_text_color="Custom",
                       text_color=(0, 0.7, 0, 1) if coin_info['price_change_percentage_24h'] > 0 else (0.7, 0, 0, 1)),
                orientation='vertical',
                padding=dp(15),
                spacing=dp(5)
            ),
            size_hint_y=None,
            height=dp(120),
            elevation=3,
            radius=[10]
        )
        self.content.add_widget(info_card)
        
        # Technical indicators card
        if latest_indicators is not None:
            indicators_card = MDCard(
                MDBoxLayout(
                    MDLabel(text="Technical Indicators", theme_text_color="Primary", font_style="H6"),
                    MDLabel(text=f"RSI (14): {latest_indicators.get('rsi', 'N/A'):.2f}" if 'rsi' in latest_indicators else "RSI: N/A"),
                    MDLabel(text=f"SMA (20): ${latest_indicators.get('sma_20', 'N/A'):.4f}" if 'sma_20' in latest_indicators else "SMA (20): N/A"),
                    MDLabel(text=f"EMA (12): ${latest_indicators.get('ema_12', 'N/A'):.4f}" if 'ema_12' in latest_indicators else "EMA (12): N/A"),
                    MDLabel(text=f"MACD: {latest_indicators.get('macd', 'N/A'):.6f}" if 'macd' in latest_indicators else "MACD: N/A"),
                    orientation='vertical',
                    padding=dp(15),
                    spacing=dp(5)
                ),
                size_hint_y=None,
                height=dp(160),
                elevation=3,
                radius=[10]
            )
            self.content.add_widget(indicators_card)
        
        # Trading signal card
        if latest_signal is not None:
            signal_type = latest_signal.get('signal', 'HOLD')
            signal_strength = latest_signal.get('signal_strength', 0)
            signal_color = {"BUY": (0, 0.8, 0, 1), "SELL": (0.8, 0, 0, 1), "HOLD": (0.8, 0.8, 0, 1)}.get(signal_type, (0.5, 0.5, 0.5, 1))
            
            signal_card = MDCard(
                MDBoxLayout(
                    MDLabel(text="Trading Signal", theme_text_color="Primary", font_style="H6"),
                    MDLabel(text=f"Signal: {signal_type}", 
                           theme_text_color="Custom", text_color=signal_color, font_style="H5"),
                    MDLabel(text=f"Strength: {signal_strength:.2f}"),
                    MDLabel(text=latest_signal.get('signal_reasons', 'No details available'), 
                           theme_text_color="Secondary"),
                    orientation='vertical',
                    padding=dp(15),
                    spacing=dp(5)
                ),
                size_hint_y=None,
                height=dp(140),
                elevation=3,
                radius=[10]
            )
            self.content.add_widget(signal_card)
    
    @mainthread
    def show_error(self, message):
        """Show error message"""
        self.content.clear_widgets()
        self.content.add_widget(MDLabel(text=message, theme_text_color="Error", halign="center"))
        Snackbar(text=message).open()


class PortfolioScreen(MDScreen):
    def __init__(self, app_instance, **kwargs):
        super().__init__(**kwargs)
        self.app_instance = app_instance
        self.name = 'portfolio'
        self.portfolio = app_instance.portfolio
        self.crypto_api = app_instance.crypto_api
        
        # Initialize auto-investor
        self.investment_analyzer = InvestmentAnalyzer(self.crypto_api)
        self.auto_investor = AutoInvestor(self.portfolio, self.investment_analyzer, self.crypto_api)
        
        # Main layout
        main_layout = MDFloatLayout()
        
        # Content layout
        content_layout = MDBoxLayout(orientation='vertical')
        
        # Modern header
        header = MDCard(
            MDBoxLayout(
                MDLabel(
                    text="💼 Portfolio", 
                    theme_text_color="Custom",
                    text_color=(0.97, 0.98, 0.99, 1),  # --text-primary
                    font_style="H5",
                    halign="left"
                ),
                MDIconButton(
                    icon="autorenew",
                    theme_icon_color="Custom",
                    icon_color=(0.02, 0.84, 0.63, 1),  # --accent-color
                    on_release=self.trigger_auto_invest
                ),
                orientation='horizontal',
                padding=dp(20),
                spacing=dp(10)
            ),
            size_hint_y=None,
            height=dp(90),
            md_bg_color=(0.06, 0.09, 0.16, 1),  # --primary-color
            radius=[0, 0, 24, 24],
            elevation=8,
            shadow_color=(0.02, 0.84, 0.63, 0.3)
        )
        content_layout.add_widget(header)
        
        # Scrollable content with tabs
        scroll = MDScrollView()
        content = MDBoxLayout(orientation='vertical', adaptive_height=True, spacing=dp(15), padding=dp(15))
        
        # Portfolio overview cards
        self.overview_container = MDBoxLayout(orientation='vertical', adaptive_height=True, spacing=dp(10))
        content.add_widget(self.overview_container)
        
        # Quick investment controls
        content.add_widget(MDLabel(
            text="⚡ Quick Actions", 
            theme_text_color="Primary", 
            font_style="H6",
            size_hint_y=None, 
            height=dp(40)
        ))
        
        # Investment amount controls with modern styling
        investment_card = MDCard(
            MDBoxLayout(
                MDLabel(
                    text="💰 Investment Amounts", 
                    theme_text_color="Custom",
                    text_color=(0.97, 0.98, 0.99, 1),  # --text-primary
                    font_style="Subtitle1"
                ),
                
                # Established coins slider
                MDBoxLayout(
                    MDLabel(text="Established Coins:", size_hint_x=0.4),
                    MDLabel(text=f"${self.auto_investor.established_coin_amount}", theme_text_color="Secondary", size_hint_x=0.2),
                    MDSlider(
                        min=100, max=10000, value=self.auto_investor.established_coin_amount, step=100,
                        size_hint_x=0.4,
                        on_value=self.update_established_amount
                    ),
                    orientation='horizontal',
                    size_hint_y=None,
                    height=dp(40)
                ),
                
                # Shitcoins slider
                MDBoxLayout(
                    MDLabel(text="Shitcoins:", size_hint_x=0.4),
                    MDLabel(text=f"${self.auto_investor.shitcoin_amount}", theme_text_color="Secondary", size_hint_x=0.2),
                    MDSlider(
                        min=50, max=5000, value=self.auto_investor.shitcoin_amount, step=50,
                        size_hint_x=0.4,
                        on_value=self.update_shitcoin_amount
                    ),
                    orientation='horizontal',
                    size_hint_y=None,
                    height=dp(40)
                ),
                
                # Modern preset buttons
                MDBoxLayout(
                    MDChip(
                        text="💼 Balanced", 
                        on_release=lambda x: self.set_preset("balanced"),
                        md_bg_color=(0.39, 0.4, 0.95, 0.8),  # --secondary-color
                        text_color=(1, 1, 1, 1)
                    ),
                    MDChip(
                        text="🚀 Aggressive", 
                        on_release=lambda x: self.set_preset("aggressive"),
                        md_bg_color=(0.02, 0.84, 0.63, 0.8),  # --accent-color
                        text_color=(1, 1, 1, 1)
                    ),
                    MDChip(
                        text="🎲 High Roller", 
                        on_release=lambda x: self.set_preset("high_roller"),
                        md_bg_color=(0.97, 0.15, 0.52, 0.8),  # --accent-secondary
                        text_color=(1, 1, 1, 1)
                    ),
                    orientation='horizontal',
                    spacing=dp(10),
                    size_hint_y=None,
                    height=dp(50)
                ),
                
                orientation='vertical',
                padding=dp(15),
                spacing=dp(10)
            ),
            size_hint_y=None,
            height=dp(220),
            elevation=8,
            radius=[16],
            md_bg_color=(0.1, 0.16, 0.24, 0.9),  # Glass effect
            shadow_color=(0.39, 0.4, 0.95, 0.2)
        )
        content.add_widget(investment_card)
        
        # Modern auto-invest status card
        self.auto_invest_status = MDCard(
            MDBoxLayout(
                MDLabel(
                    text="🤖 Auto-Investor Status", 
                    theme_text_color="Custom",
                    text_color=(0.97, 0.98, 0.99, 1),  # --text-primary
                    font_style="Subtitle1"
                ),
                MDLabel(
                    text="Ready to invest", 
                    theme_text_color="Custom",
                    text_color=(0.8, 0.82, 0.89, 1)  # --text-secondary
                ),
                MDRaisedButton(
                    text="RUN AUTO-INVEST",
                    on_release=self.trigger_auto_invest,
                    md_bg_color=(0.02, 0.84, 0.63, 1),  # --accent-color
                    theme_text_color="Custom",
                    text_color=(1, 1, 1, 1),
                    elevation=6
                ),
                orientation='vertical',
                padding=dp(18),
                spacing=dp(12)
            ),
            size_hint_y=None,
            height=dp(140),
            elevation=8,
            radius=[16],
            md_bg_color=(0.1, 0.16, 0.24, 0.9),  # Glass effect
            shadow_color=(0.02, 0.84, 0.63, 0.3)
        )
        content.add_widget(self.auto_invest_status)
        
        # Positions list
        content.add_widget(MDLabel(
            text="📊 Your Positions", 
            theme_text_color="Primary", 
            font_style="H6",
            size_hint_y=None, 
            height=dp(40)
        ))
        
        self.positions_list = MDList()
        content.add_widget(self.positions_list)
        
        scroll.add_widget(content)
        content_layout.add_widget(scroll)
        main_layout.add_widget(content_layout)
        
        # Modern floating action button with gradient
        fab = MDFloatingActionButton(
            icon="plus",
            pos_hint={"center_x": 0.9, "center_y": 0.1},
            on_release=self.show_trade_dialog,
            md_bg_color=(0.39, 0.4, 0.95, 1),  # --secondary-color
            theme_icon_color="Custom",
            icon_color=(1, 1, 1, 1),
            elevation=12
        )
        main_layout.add_widget(fab)
        
        self.add_widget(main_layout)
        
        # Load portfolio data
        Clock.schedule_once(lambda dt: self.refresh_portfolio(), 1)
    
    def update_established_amount(self, instance, value):
        """Update established coin investment amount"""
        self.auto_investor.configure_auto_investment(established_coin_amount=int(value))
        # Update label
        parent_layout = instance.parent
        parent_layout.children[1].text = f"${int(value)}"
    
    def update_shitcoin_amount(self, instance, value):
        """Update shitcoin investment amount"""
        self.auto_investor.configure_auto_investment(shitcoin_amount=int(value))
        # Update label
        parent_layout = instance.parent
        parent_layout.children[1].text = f"${int(value)}"
    
    def set_preset(self, preset_type):
        """Set investment preset"""
        presets = {
            "balanced": {"established": 1000, "shitcoin": 500},
            "aggressive": {"established": 2500, "shitcoin": 1000},
            "high_roller": {"established": 5000, "shitcoin": 2000}
        }
        
        if preset_type in presets:
            preset = presets[preset_type]
            self.auto_investor.configure_auto_investment(
                established_coin_amount=preset["established"],
                shitcoin_amount=preset["shitcoin"]
            )
            
            # Update sliders and labels
            self.refresh_investment_controls()
            Snackbar(text=f"Set to {preset_type.title()} mode!").open()
    
    def refresh_investment_controls(self):
        """Refresh investment control displays"""
        # This would update the slider values and labels
        # For now, just show confirmation
        pass
    
    def trigger_auto_invest(self, instance=None):
        """Trigger auto-investment"""
        def run_auto_invest():
            try:
                result = self.auto_investor.auto_invest()
                Clock.schedule_once(lambda dt: self.show_auto_invest_result(result), 0)
            except Exception as e:
                Clock.schedule_once(lambda dt: Snackbar(text=f"Auto-invest failed: {str(e)}").open(), 0)
        
        # Update status
        self.auto_invest_status.children[0].children[1].text = "🔄 Running auto-investment..."
        Snackbar(text="🤖 Running auto-investment analysis...").open()
        
        # Run in background
        threading.Thread(target=run_auto_invest, daemon=True).start()
    
    @mainthread
    def show_auto_invest_result(self, result):
        """Show auto-investment results"""
        if result['status'] == 'success':
            investments = result.get('investments', [])
            message = f"✅ Auto-invested in {len(investments)} opportunities!"
            self.auto_invest_status.children[0].children[1].text = f"Last run: {len(investments)} investments"
        else:
            message = f"ℹ️ {result.get('message', 'No investments made')}"
            self.auto_invest_status.children[0].children[1].text = "Ready to invest"
        
        Snackbar(text=message).open()
        self.refresh_portfolio()
    
    def refresh_portfolio(self):
        """Refresh portfolio data"""
        summary = self.portfolio.get_portfolio_summary()
        positions = self.portfolio.get_positions()
        
        # Update overview card
        self.overview_card.clear_widgets()
        overview_layout = MDBoxLayout(orientation='horizontal', padding=dp(15))
        
        overview_layout.add_widget(MDBoxLayout(
            MDLabel(text="Cash", theme_text_color="Secondary"),
            MDLabel(text=f"${summary['cash_balance']:.2f}", theme_text_color="Primary", font_style="H6"),
            orientation='vertical'
        ))
        
        overview_layout.add_widget(MDBoxLayout(
            MDLabel(text="Positions", theme_text_color="Secondary"),
            MDLabel(text=str(summary['total_positions']), theme_text_color="Primary", font_style="H6"),
            orientation='vertical'
        ))
        
        overview_layout.add_widget(MDBoxLayout(
            MDLabel(text="Trades", theme_text_color="Secondary"),
            MDLabel(text=str(summary['total_trades']), theme_text_color="Primary", font_style="H6"),
            orientation='vertical'
        ))
        
        self.overview_card.add_widget(overview_layout)
        
        # Update positions list
        self.positions_list.clear_widgets()
        
        if positions:
            for position in positions:
                try:
                    # Get current price
                    current_price = self.crypto_api.get_current_price(position['symbol'].lower())
                    if current_price:
                        market_value = current_price * position['quantity']
                        cost_basis = position['avg_price'] * position['quantity']
                        pnl = market_value - cost_basis
                        pnl_pct = (pnl / cost_basis) * 100 if cost_basis > 0 else 0
                        
                        pnl_text = f"P&L: ${pnl:.2f} ({pnl_pct:+.1f}%)"
                        pnl_color = (0, 0.7, 0, 1) if pnl >= 0 else (0.7, 0, 0, 1)
                    else:
                        market_value = position['avg_price'] * position['quantity']
                        pnl_text = "P&L: N/A"
                        pnl_color = (0.5, 0.5, 0.5, 1)
                    
                    position_item = ThreeLineListItem(
                        text=f"{position['symbol'].upper()}",
                        secondary_text=f"Qty: {position['quantity']:.6f} | Avg: ${position['avg_price']:.4f}",
                        tertiary_text=f"Value: ${market_value:.2f} | {pnl_text}",
                        on_release=lambda x, symbol=position['symbol']: self.show_position_actions(symbol)
                    )
                    self.positions_list.add_widget(position_item)
                    
                except Exception as e:
                    print(f"Error processing position {position['symbol']}: {e}")
        else:
            self.positions_list.add_widget(OneLineListItem(text="No positions found. Start trading!"))
    
    def show_trade_dialog(self):
        """Show trading dialog"""
        dialog_content = MDBoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=None)
        dialog_content.bind(minimum_height=dialog_content.setter('height'))
        
        # Trade type
        trade_type_spinner = Spinner(text='Buy', values=['Buy', 'Sell'], size_hint_y=None, height=dp(40))
        dialog_content.add_widget(MDLabel(text="Trade Type:"))
        dialog_content.add_widget(trade_type_spinner)
        
        # Symbol input
        symbol_input = MDTextField(hint_text="Symbol (e.g., BTC)")
        dialog_content.add_widget(symbol_input)
        
        # Quantity input
        quantity_input = MDTextField(hint_text="Quantity", input_filter='float')
        dialog_content.add_widget(quantity_input)
        
        # Price input
        price_input = MDTextField(hint_text="Price (USD)", input_filter='float')
        dialog_content.add_widget(price_input)
        
        def execute_trade(*args):
            try:
                trade_type = trade_type_spinner.text
                symbol = symbol_input.text.upper()
                quantity = float(quantity_input.text)
                price = float(price_input.text)
                
                if trade_type == 'Buy':
                    self.portfolio.buy(symbol, quantity, price)
                else:
                    self.portfolio.sell(symbol, quantity, price)
                
                self.dialog.dismiss()
                self.refresh_portfolio()
                Snackbar(text=f"{trade_type} order executed successfully!").open()
                
            except Exception as e:
                Snackbar(text=f"Trade failed: {str(e)}").open()
        
        def cancel_trade(*args):
            self.dialog.dismiss()
        
        self.dialog = MDDialog(
            title="Execute Trade",
            type="custom",
            content_cls=dialog_content,
            buttons=[
                MDRaisedButton(text="Cancel", on_release=cancel_trade),
                MDRaisedButton(text="Execute", on_release=execute_trade)
            ]
        )
        self.dialog.open()
    
    def show_position_actions(self, symbol):
        """Show actions for a specific position"""
        def sell_25_percent(*args):
            try:
                position = self.portfolio.get_position(symbol)
                if position:
                    sell_quantity = position['quantity'] * 0.25
                    current_price = self.crypto_api.get_current_price(symbol.lower())
                    if current_price:
                        self.portfolio.sell(symbol, sell_quantity, current_price)
                        self.refresh_portfolio()
                        Snackbar(text=f"Sold 25% of {symbol}").open()
                    else:
                        Snackbar(text="Unable to get current price").open()
            except Exception as e:
                Snackbar(text=f"Sell failed: {str(e)}").open()
        
        self.position_dialog = MDDialog(
            title=f"{symbol} Actions",
            buttons=[
                MDRaisedButton(text="Sell 25%", on_release=sell_25_percent),
                MDRaisedButton(text="Close", on_release=lambda x: self.position_dialog.dismiss())
            ]
        )
        self.position_dialog.open()


class AlertsScreen(MDScreen):
    def __init__(self, app_instance, **kwargs):
        super().__init__(**kwargs)
        self.app_instance = app_instance
        self.name = 'alerts'
        self.alerts = app_instance.alerts
        self.crypto_api = app_instance.crypto_api
        
        # Main layout
        main_layout = MDBoxLayout(orientation='vertical')
        
        # Top app bar
        toolbar = MDTopAppBar(
            title="Price Alerts",
            left_action_items=[["menu", lambda x: self.app_instance.toggle_nav_drawer()]],
            right_action_items=[["plus", lambda x: self.show_alert_dialog()]]
        )
        main_layout.add_widget(toolbar)
        
        # Scrollable content
        scroll = MDScrollView()
        self.content = MDBoxLayout(orientation='vertical', adaptive_height=True, spacing=dp(10), padding=dp(10))
        
        # Active alerts list
        self.content.add_widget(MDLabel(text="Active Alerts", theme_text_color="Primary", font_style="H6"))
        self.alerts_list = MDList()
        self.content.add_widget(self.alerts_list)
        
        # Triggered alerts
        self.content.add_widget(MDLabel(text="Triggered Alerts", theme_text_color="Primary", font_style="H6"))
        self.triggered_list = MDList()
        self.content.add_widget(self.triggered_list)
        
        scroll.add_widget(self.content)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
        
        # Load alerts
        Clock.schedule_once(lambda dt: self.refresh_alerts(), 1)
    
    def refresh_alerts(self):
        """Refresh alerts display"""
        # Check alerts against current market data
        self.check_active_alerts()
        
        # Update active alerts list
        active_alerts = self.alerts.get_active_alerts()
        self.alerts_list.clear_widgets()
        
        if active_alerts:
            for i, alert in enumerate(active_alerts):
                alert_text = f"{alert['coin'].title()}: {alert['type']} {alert['threshold']}"
                created_text = f"Created: {alert['created_at'].strftime('%m/%d %H:%M')}"
                
                alert_item = TwoLineListItem(
                    text=alert_text,
                    secondary_text=created_text,
                    on_release=lambda x, idx=i: self.delete_alert(idx)
                )
                self.alerts_list.add_widget(alert_item)
        else:
            self.alerts_list.add_widget(OneLineListItem(text="No active alerts"))
        
        # Update triggered alerts list
        triggered_alerts = self.alerts.get_triggered_alerts()
        self.triggered_list.clear_widgets()
        
        if triggered_alerts:
            for alert in triggered_alerts[-10:]:  # Show last 10
                triggered_text = f"{alert['coin'].title()}: {alert['type']} {alert['threshold']}"
                time_text = f"Triggered: {alert.get('triggered_at', 'Unknown')}"
                
                triggered_item = TwoLineListItem(
                    text=triggered_text,
                    secondary_text=time_text
                )
                self.triggered_list.add_widget(triggered_item)
        else:
            self.triggered_list.add_widget(OneLineListItem(text="No triggered alerts"))
    
    def check_active_alerts(self):
        """Check active alerts against current market data"""
        try:
            active_alerts = self.alerts.get_active_alerts()
            if active_alerts:
                # Get unique coins
                alert_coins = list(set([alert['coin'] for alert in active_alerts]))
                market_data = self.crypto_api.get_market_data(alert_coins)
                
                # Check alerts
                newly_triggered = self.alerts.check_all_alerts(market_data)
                
                if newly_triggered:
                    for alert in newly_triggered:
                        Snackbar(text=f"Alert triggered: {alert['coin']} {alert['type']} {alert['threshold']}").open()
        except Exception as e:
            print(f"Error checking alerts: {e}")
    
    def show_alert_dialog(self):
        """Show alert creation dialog"""
        dialog_content = MDBoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=None)
        dialog_content.bind(minimum_height=dialog_content.setter('height'))
        
        # Coin selection
        coin_spinner = Spinner(
            text='bitcoin',
            values=['bitcoin', 'ethereum', 'cardano', 'solana', 'chainlink'],
            size_hint_y=None,
            height=dp(40)
        )
        dialog_content.add_widget(MDLabel(text="Cryptocurrency:"))
        dialog_content.add_widget(coin_spinner)
        
        # Alert type
        alert_type_spinner = Spinner(
            text='Price Above',
            values=['Price Above', 'Price Below', '% Change Above', '% Change Below'],
            size_hint_y=None,
            height=dp(40)
        )
        dialog_content.add_widget(MDLabel(text="Alert Type:"))
        dialog_content.add_widget(alert_type_spinner)
        
        # Threshold input
        threshold_input = MDTextField(hint_text="Threshold value", input_filter='float')
        dialog_content.add_widget(threshold_input)
        
        def create_alert(*args):
            try:
                coin = coin_spinner.text
                alert_type = alert_type_spinner.text
                threshold = float(threshold_input.text)
                
                self.alerts.add_alert(coin, alert_type, threshold)
                self.dialog.dismiss()
                self.refresh_alerts()
                Snackbar(text="Alert created successfully!").open()
                
            except Exception as e:
                Snackbar(text=f"Failed to create alert: {str(e)}").open()
        
        def cancel_alert(*args):
            self.dialog.dismiss()
        
        self.dialog = MDDialog(
            title="Create Alert",
            type="custom",
            content_cls=dialog_content,
            buttons=[
                MDRaisedButton(
                    text="Cancel", 
                    on_release=cancel_alert,
                    md_bg_color=(0.58, 0.64, 0.74, 1),  # --text-muted
                    theme_text_color="Custom",
                    text_color=(1, 1, 1, 1)
                ),
                MDRaisedButton(
                    text="Create", 
                    on_release=create_alert,
                    md_bg_color=(0.02, 0.84, 0.63, 1),  # --accent-color
                    theme_text_color="Custom",
                    text_color=(1, 1, 1, 1)
                )
            ]
        )
        self.dialog.open()
    
    def delete_alert(self, alert_index):
        """Delete an alert"""
        try:
            self.alerts.remove_alert(alert_index)
            self.refresh_alerts()
            Snackbar(text="Alert deleted").open()
        except Exception as e:
            Snackbar(text=f"Failed to delete alert: {str(e)}").open()


class CryptoMonitorApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = "Crypto Market Monitor"
        # Modern dark theme with custom colors
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Indigo"  # Modern indigo
        self.theme_cls.accent_palette = "Teal"  # Teal accent
        self.theme_cls.primary_hue = "600"
        self.theme_cls.accent_hue = "400"
        # Custom background color for modern dark theme
        self.theme_cls.bg_dark = "#0f172a"  # --primary-color
        
        # Initialize backend services
        self.crypto_api = CryptoAPI()
        self.ta = TechnicalAnalysis()
        self.portfolio = Portfolio()
        self.alerts = AlertSystem()
        
        # App settings
        self.selected_coins = ['bitcoin', 'ethereum', 'cardano']
        self.selected_coin = 'bitcoin'
    
    def build(self):
        """Build the modern mobile app interface"""
        # Main layout
        main_layout = MDBoxLayout(orientation='vertical')
        
        # Modern bottom navigation with trendy colors
        bottom_nav = MDBottomNavigation(
            panel_color=(0.06, 0.09, 0.16, 1),  # --primary-color
            selected_color_background=(0.39, 0.4, 0.95, 0.2),  # --secondary-color with transparency
            text_color_active=(0.02, 0.84, 0.63, 1),  # --accent-color
            text_color_normal=(0.58, 0.64, 0.74, 1)  # --text-muted
        )
        
        # Dashboard tab
        dashboard_tab = MDBottomNavigationItem(
            name='dashboard',
            text='Home',
            icon='home'
        )
        dashboard_tab.add_widget(DashboardScreen(self))
        bottom_nav.add_widget(dashboard_tab)
        
        # Portfolio tab
        portfolio_tab = MDBottomNavigationItem(
            name='portfolio',
            text='Portfolio',
            icon='wallet'
        )
        portfolio_tab.add_widget(PortfolioScreen(self))
        bottom_nav.add_widget(portfolio_tab)
        
        # Analysis tab
        analysis_tab = MDBottomNavigationItem(
            name='analysis',
            text='Analysis',
            icon='chart-line'
        )
        analysis_tab.add_widget(TechnicalAnalysisScreen(self))
        bottom_nav.add_widget(analysis_tab)
        
        # Alerts tab  
        alerts_tab = MDBottomNavigationItem(
            name='alerts',
            text='Alerts',
            icon='bell'
        )
        alerts_tab.add_widget(AlertsScreen(self))
        bottom_nav.add_widget(alerts_tab)
        
        main_layout.add_widget(bottom_nav)
        
        # Set up auto-refresh
        Clock.schedule_interval(self.auto_refresh, 30)  # Every 30 seconds
        
        return main_layout
    
    def toggle_nav_drawer(self):
        """Toggle navigation drawer (legacy method for compatibility)"""
        pass
    
    def auto_refresh(self, dt):
        """Auto-refresh data on active screen"""
        # Only refresh if app is active and not in background
        try:
            # Get current active screen from bottom navigation
            current_tab = getattr(self, 'current_tab', None)
            if current_tab and hasattr(current_tab, 'children') and current_tab.children:
                current_screen = current_tab.children[0]
                
                if hasattr(current_screen, 'refresh_data'):
                    current_screen.refresh_data()
                elif hasattr(current_screen, 'refresh_portfolio'):
                    current_screen.refresh_portfolio()
                elif hasattr(current_screen, 'refresh_alerts'):
                    current_screen.refresh_alerts()
        except Exception as e:
            print(f"Auto-refresh error: {e}")


if __name__ == '__main__':
    CryptoMonitorApp().run()