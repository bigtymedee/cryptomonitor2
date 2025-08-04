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

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.selectioncontrol import MDSwitch
from kivymd.uix.card import MDCard
from kivymd.uix.list import MDList, OneLineListItem, TwoLineListItem, ThreeLineListItem
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.navigationdrawer import MDNavigationLayout, MDNavigationDrawer
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.dialog import MDDialog
from kivymd.uix.snackbar import Snackbar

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
        
        # Main layout
        main_layout = MDBoxLayout(orientation='vertical')
        
        # Top app bar
        toolbar = MDTopAppBar(
            title="Crypto Market Monitor",
            left_action_items=[["menu", lambda x: self.app_instance.toggle_nav_drawer()]],
            right_action_items=[["refresh", lambda x: self.refresh_data()]]
        )
        main_layout.add_widget(toolbar)
        
        # Scrollable content
        scroll = MDScrollView()
        content = MDBoxLayout(orientation='vertical', adaptive_height=True, spacing=dp(10), padding=dp(10))
        
        # Market overview cards
        self.market_cards = MDGridLayout(cols=2, adaptive_height=True, spacing=dp(10))
        content.add_widget(self.market_cards)
        
        # Coins list
        self.coins_list = MDList()
        content.add_widget(MDLabel(text="Market Data & Signals", theme_text_color="Primary", size_hint_y=None, height=dp(40)))
        content.add_widget(self.coins_list)
        
        scroll.add_widget(content)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
        
        # Load initial data
        Clock.schedule_once(lambda dt: self.load_market_data(), 1)
    
    def refresh_data(self):
        """Refresh market data"""
        self.load_market_data()
        Snackbar(text="Refreshing market data...").open()
    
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
        """Update UI with market data"""
        # Clear existing cards and list
        self.market_cards.clear_widgets()
        self.coins_list.clear_widgets()
        
        # Calculate overview metrics
        total_market_cap = market_data['market_cap'].sum()
        avg_change = market_data['price_change_percentage_24h'].mean()
        positive_count = len(market_data[market_data['price_change_percentage_24h'] > 0])
        total_count = len(market_data)
        
        # Market overview cards
        cards_data = [
            ("Market Cap", f"${total_market_cap/1e9:.1f}B"),
            ("Avg Change", f"{avg_change:.2f}%"),
            ("Gainers", f"{positive_count}/{total_count}"),
            ("Sentiment", "Bullish" if positive_count > total_count/2 else "Bearish")
        ]
        
        for title, value in cards_data:
            card = MDCard(
                MDBoxLayout(
                    MDLabel(text=title, theme_text_color="Primary", halign="center"),
                    MDLabel(text=value, theme_text_color="Custom", 
                           text_color=(0, 0.7, 0, 1) if "%" in value and float(value.replace("%", "")) > 0 else (0.7, 0, 0, 1) if "%" in value else (0, 0, 0, 1),
                           halign="center", font_style="H6"),
                    orientation='vertical',
                    padding=dp(10),
                    spacing=dp(5)
                ),
                size_hint_y=None,
                height=dp(100),
                elevation=2,
                radius=[5]
            )
            self.market_cards.add_widget(card)
        
        # Coins list with signals
        for _, coin in market_data.iterrows():
            try:
                # Get basic signal
                signal = self.get_quick_signal(coin)
                signal_color = {"BUY": (0, 0.8, 0, 1), "SELL": (0.8, 0, 0, 1), "HOLD": (0.8, 0.8, 0, 1)}.get(signal, (0.5, 0.5, 0.5, 1))
                
                # Create coin item
                coin_item = ThreeLineListItem(
                    text=f"{coin['name']} ({coin['symbol'].upper()})",
                    secondary_text=f"${coin['current_price']:.4f}",
                    tertiary_text=f"24h: {coin['price_change_percentage_24h']:.2f}% | Signal: {signal}",
                    on_release=lambda x, coin_id=coin['id']: self.show_coin_details(coin_id)
                )
                self.coins_list.add_widget(coin_item)
                
            except Exception as e:
                print(f"Error processing coin {coin.get('name', 'Unknown')}: {e}")
    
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
        # Note: Spinner binding will work when app runs on mobile device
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
        
        # Main layout
        main_layout = MDBoxLayout(orientation='vertical')
        
        # Top app bar
        toolbar = MDTopAppBar(
            title="Portfolio",
            left_action_items=[["menu", lambda x: self.app_instance.toggle_nav_drawer()]],
            right_action_items=[["plus", lambda x: self.show_trade_dialog()], ["robot", lambda x: self.run_auto_investment()]]
        )
        main_layout.add_widget(toolbar)
        
        # Scrollable content
        scroll = MDScrollView()
        self.content = MDBoxLayout(orientation='vertical', adaptive_height=True, spacing=dp(10), padding=dp(10))
        
        # Portfolio overview
        self.overview_card = MDCard(size_hint_y=None, height=dp(100), elevation=3, radius=[10])
        self.content.add_widget(self.overview_card)
        
        # Positions list
        self.content.add_widget(MDLabel(text="Positions", theme_text_color="Primary", font_style="H6"))
        self.positions_list = MDList()
        self.content.add_widget(self.positions_list)
        
        scroll.add_widget(self.content)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
        
        # Load portfolio data and check for auto-investment opportunities
        Clock.schedule_once(lambda dt: self.refresh_portfolio(), 1)
        Clock.schedule_once(lambda dt: self.check_auto_investment(), 2)
    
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
    
    def run_auto_investment(self):
        """Run auto-investment analysis and make automatic trades"""
        try:
            # Show loading snackbar
            Snackbar(text="Running auto-investment analysis...").open()
            
            # Run auto-investment
            result = self.app_instance.auto_investor.auto_invest()
            
            if result['status'] == 'completed':
                if result['investments']:
                    investment_count = len(result['investments'])
                    total_invested = result['total_invested']
                    
                    # Show details of investments
                    detail_lines = []
                    for inv in result['investments']:
                        detail_lines.append(f"• {inv['name']} (${inv['amount']:.0f})")
                        if 'top_platforms' in inv and inv['top_platforms']:
                            detail_lines.append(f"  Trade on: {', '.join(inv['top_platforms'][:2])}")
                        else:
                            detail_lines.append(f"  Trade on: Binance, KuCoin")
                    
                    detail_text = "\n".join(detail_lines)
                    
                    # Create detailed dialog
                    content = MDLabel(
                        text=f"New Investments:\n{detail_text}",
                        theme_text_color="Primary"
                    )
                    
                    dialog = MDDialog(
                        title="Auto-Investment Complete!",
                        content_cls=content,
                        buttons=[MDFlatButton(text="OK", on_release=lambda x: dialog.dismiss())]
                    )
                    dialog.open()
                else:
                    Snackbar(text="No suitable investments found at this time").open()
            elif result['status'] == 'insufficient_funds':
                Snackbar(text="Insufficient funds for auto-investment").open()
            elif result['status'] == 'max_positions':
                Snackbar(text="Portfolio at maximum capacity").open()
            else:
                Snackbar(text=f"Auto-investment skipped: {result['message']}").open()
                
            # Refresh the portfolio display
            self.refresh_portfolio()
            
        except Exception as e:
            Snackbar(text=f"Auto-investment failed: {str(e)}").open()
    
    def check_auto_investment(self):
        """Automatically check for investment opportunities"""
        try:
            # Check if auto-investment should run
            if self.app_instance.auto_investor.should_check_investments():
                result = self.app_instance.auto_investor.auto_invest()
                
                if result['status'] == 'completed' and result['investments']:
                    # Show subtle notification for automatic investments
                    investment_count = len(result['investments'])
                    Snackbar(text=f"🤖 Auto-invested in {investment_count} opportunities!").open()
                    self.refresh_portfolio()
                    
        except Exception as e:
            # Silent fail for automatic checks to avoid disrupting user experience
            print(f"Auto-investment check failed: {e}")
    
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
                MDRaisedButton(text="Cancel", on_release=cancel_alert),
                MDRaisedButton(text="Create", on_release=create_alert)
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


class InvestmentScreen(MDScreen):
    def __init__(self, app_instance, **kwargs):
        super().__init__(**kwargs)
        self.app_instance = app_instance
        self.name = 'investment'
        self.crypto_api = app_instance.crypto_api
        self.investment_analyzer = app_instance.investment_analyzer
        
        # Main layout
        main_layout = MDBoxLayout(orientation='vertical')
        
        # Top app bar
        toolbar = MDTopAppBar(
            title="Investment Opportunities",
            left_action_items=[["menu", lambda x: self.app_instance.toggle_nav_drawer()]],
            right_action_items=[["refresh", lambda x: self.refresh_investments()]]
        )
        main_layout.add_widget(toolbar)
        
        # Tab selection
        tab_layout = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), padding=dp(5))
        
        self.top_performers_btn = MDRaisedButton(
            text="Top Performers",
            size_hint_x=0.5,
            on_release=lambda x: self.show_top_performers()
        )
        tab_layout.add_widget(self.top_performers_btn)
        
        self.shitcoins_btn = MDRaisedButton(
            text="Shitcoins",
            size_hint_x=0.5,
            on_release=lambda x: self.show_shitcoins()
        )
        tab_layout.add_widget(self.shitcoins_btn)
        
        main_layout.add_widget(tab_layout)
        
        # Scrollable content
        scroll = MDScrollView()
        self.content = MDBoxLayout(orientation='vertical', adaptive_height=True, spacing=dp(10), padding=dp(10))
        
        # Initial message
        self.content.add_widget(MDLabel(
            text="Select 'Top Performers' for established coins or 'Shitcoins' for high-risk opportunities",
            theme_text_color="Secondary",
            halign="center"
        ))
        
        scroll.add_widget(self.content)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
    
    def refresh_investments(self):
        """Refresh investment data"""
        Snackbar(text="Refreshing investment opportunities...").open()
    
    def show_top_performers(self):
        """Show top performing coins"""
        def fetch_data():
            try:
                top_performers = self.investment_analyzer.analyze_top_performers()
                Clock.schedule_once(lambda dt: self.update_top_performers_ui(top_performers), 0)
            except Exception as e:
                Clock.schedule_once(lambda dt: self.show_error(f"Error: {str(e)}"), 0)
        
        self.content.clear_widgets()
        self.content.add_widget(MDLabel(text="Loading top performers...", theme_text_color="Primary", halign="center"))
        threading.Thread(target=fetch_data, daemon=True).start()
    
    def show_shitcoins(self):
        """Show shitcoin opportunities"""
        def fetch_data():
            try:
                shitcoins = self.investment_analyzer.analyze_shitcoins()
                Clock.schedule_once(lambda dt: self.update_shitcoins_ui(shitcoins), 0)
            except Exception as e:
                Clock.schedule_once(lambda dt: self.show_error(f"Error: {str(e)}"), 0)
        
        self.content.clear_widgets()
        self.content.add_widget(MDLabel(text="Loading shitcoin opportunities...", theme_text_color="Primary", halign="center"))
        threading.Thread(target=fetch_data, daemon=True).start()
    
    @mainthread
    def update_top_performers_ui(self, top_performers):
        """Update UI with top performers"""
        self.content.clear_widgets()
        
        if top_performers.empty:
            self.content.add_widget(MDLabel(text="No data available", theme_text_color="Error"))
            return
        
        # Summary card
        summary_card = MDCard(
            MDBoxLayout(
                MDLabel(text="Top Investment Opportunities", theme_text_color="Primary", font_style="H6"),
                MDLabel(text=f"Found {len(top_performers)} opportunities", theme_text_color="Secondary"),
                orientation='vertical',
                padding=dp(15),
                spacing=dp(5)
            ),
            size_hint_y=None,
            height=dp(80),
            elevation=3,
            radius=[10]
        )
        self.content.add_widget(summary_card)
        
        # Top opportunities
        for i, (_, coin) in enumerate(top_performers.head(10).iterrows()):
            try:
                recommendation_color = {
                    'STRONG BUY': (0, 0.8, 0, 1),
                    'BUY': (0, 0.6, 0, 1),
                    'HOLD': (0.8, 0.8, 0, 1),
                    'WEAK BUY': (0.8, 0.4, 0, 1),
                    'AVOID': (0.8, 0, 0, 1)
                }.get(coin['recommendation'], (0.5, 0.5, 0.5, 1))
                
                coin_card = MDCard(
                    MDBoxLayout(
                        MDLabel(text=f"#{i+1} {coin['name']} ({coin['symbol'].upper()})", 
                               theme_text_color="Primary", font_style="Subtitle1"),
                        MDLabel(text=f"Score: {coin['investment_score']:.1f}/10 | Return: {coin['potential_return']:.1f}%"),
                        MDLabel(text=f"Recommendation: {coin['recommendation']}", 
                               theme_text_color="Custom", text_color=recommendation_color),
                        orientation='vertical',
                        padding=dp(15),
                        spacing=dp(3)
                    ),
                    size_hint_y=None,
                    height=dp(100),
                    elevation=2,
                    radius=[5]
                )
                self.content.add_widget(coin_card)
            except Exception as e:
                print(f"Error processing coin: {e}")
    
    @mainthread
    def update_shitcoins_ui(self, shitcoins):
        """Update UI with shitcoins"""
        self.content.clear_widgets()
        
        if shitcoins.empty:
            self.content.add_widget(MDLabel(text="No shitcoin data available", theme_text_color="Error"))
            return
        
        # Warning card
        warning_card = MDCard(
            MDBoxLayout(
                MDLabel(text="⚠️ HIGH RISK WARNING", theme_text_color="Custom", 
                       text_color=(1, 0, 0, 1), font_style="H6"),
                MDLabel(text="These are highly speculative investments. Only invest what you can afford to lose!",
                       theme_text_color="Secondary"),
                orientation='vertical',
                padding=dp(15),
                spacing=dp(5)
            ),
            size_hint_y=None,
            height=dp(90),
            elevation=3,
            radius=[10],
            md_bg_color=(1, 0.9, 0.9, 1)
        )
        self.content.add_widget(warning_card)
        
        # Shitcoin opportunities
        for i, (_, coin) in enumerate(shitcoins.head(15).iterrows()):
            try:
                risk_color = {
                    'EXTREME': (1, 0, 0, 1),
                    'HIGH': (1, 0.4, 0, 1),
                    'MEDIUM': (1, 0.8, 0, 1),
                    'LOW': (0, 0.8, 0, 1)
                }.get(coin['risk_level'], (0.5, 0.5, 0.5, 1))
                
                coin_card = MDCard(
                    MDBoxLayout(
                        MDLabel(text=f"#{i+1} {coin['name']} ({coin['symbol'].upper()})", 
                               theme_text_color="Primary", font_style="Subtitle1"),
                        MDLabel(text=f"Price: ${coin['current_price']:.6f} | Market Cap: ${coin['market_cap']/1e6:.1f}M"),
                        MDLabel(text=f"Score: {coin['shitcoin_score']:.1f}/10 | Risk: {coin['risk_level']}", 
                               theme_text_color="Custom", text_color=risk_color),
                        MDLabel(text=f"Potential: {coin['potential_return']:.0f}% | {coin['recommendation']}"),
                        orientation='vertical',
                        padding=dp(15),
                        spacing=dp(3)
                    ),
                    size_hint_y=None,
                    height=dp(120),
                    elevation=2,
                    radius=[5]
                )
                self.content.add_widget(coin_card)
            except Exception as e:
                print(f"Error processing shitcoin: {e}")
    
    @mainthread
    def show_error(self, message):
        """Show error message"""
        self.content.clear_widgets()
        self.content.add_widget(MDLabel(text=message, theme_text_color="Error", halign="center"))
        Snackbar(text=message).open()


class CryptoMonitorApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Blue"
        
        # Initialize backend services
        self.crypto_api = CryptoAPI()
        self.ta = TechnicalAnalysis()
        self.portfolio = Portfolio()
        self.alerts = AlertSystem()
        self.investment_analyzer = InvestmentAnalyzer(self.crypto_api)
        self.auto_investor = AutoInvestor(self.portfolio, self.investment_analyzer, self.crypto_api)
        
        # App settings
        self.selected_coins = ['bitcoin', 'ethereum', 'cardano']
        self.selected_coin = 'bitcoin'
    
    def build(self):
        """Build the app interface"""
        # Main navigation layout
        self.nav_layout = MDNavigationLayout()
        
        # Screen manager
        self.screen_manager = MDScreenManager()
        
        # Add screens
        self.screen_manager.add_widget(DashboardScreen(self))
        self.screen_manager.add_widget(TechnicalAnalysisScreen(self))
        self.screen_manager.add_widget(PortfolioScreen(self))
        self.screen_manager.add_widget(AlertsScreen(self))
        self.screen_manager.add_widget(InvestmentScreen(self))
        
        self.nav_layout.add_widget(self.screen_manager)
        
        # Navigation drawer
        self.nav_drawer = MDNavigationDrawer()
        nav_content = MDBoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        
        # Navigation items
        nav_items = [
            ("Dashboard", "dashboard"),
            ("Technical Analysis", "technical_analysis"),
            ("Portfolio", "portfolio"),
            ("Alerts", "alerts"),
            ("Investment Opportunities", "investment")
        ]
        
        nav_content.add_widget(MDLabel(
            text="Crypto Monitor",
            theme_text_color="Primary",
            font_style="H5",
            size_hint_y=None,
            height=dp(60)
        ))
        
        for title, screen_name in nav_items:
            nav_button = MDRaisedButton(
                text=title,
                size_hint_y=None,
                height=dp(40),
                on_release=lambda x, screen=screen_name: self.switch_screen(screen)
            )
            nav_content.add_widget(nav_button)
        
        # Settings section
        nav_content.add_widget(MDLabel(text="Settings", theme_text_color="Primary", font_style="H6"))
        
        # Auto-refresh toggle
        refresh_layout = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40))
        refresh_layout.add_widget(MDLabel(text="Auto-refresh"))
        self.auto_refresh_switch = MDSwitch(active=True)
        refresh_layout.add_widget(self.auto_refresh_switch)
        nav_content.add_widget(refresh_layout)
        
        self.nav_drawer.add_widget(nav_content)
        self.nav_layout.add_widget(self.nav_drawer)
        
        # Set up auto-refresh
        if self.auto_refresh_switch.active:
            Clock.schedule_interval(self.auto_refresh, 30)  # Every 30 seconds
        
        return self.nav_layout
    
    def switch_screen(self, screen_name):
        """Switch to specified screen"""
        self.screen_manager.current = screen_name
        self.nav_drawer.set_state("close")
    
    def toggle_nav_drawer(self):
        """Toggle navigation drawer"""
        if self.nav_drawer.state == "open":
            self.nav_drawer.set_state("close")
        else:
            self.nav_drawer.set_state("open")
    
    def auto_refresh(self, dt):
        """Auto-refresh data"""
        if self.auto_refresh_switch.active:
            current_screen = self.screen_manager.current_screen
            if hasattr(current_screen, 'refresh_data') and callable(getattr(current_screen, 'refresh_data')):
                current_screen.refresh_data()
            elif hasattr(current_screen, 'refresh_portfolio') and callable(getattr(current_screen, 'refresh_portfolio')):
                current_screen.refresh_portfolio()
            elif hasattr(current_screen, 'refresh_alerts') and callable(getattr(current_screen, 'refresh_alerts')):
                current_screen.refresh_alerts()


if __name__ == '__main__':
    CryptoMonitorApp().run()