# Crypto Market Monitor

## Overview

A comprehensive cryptocurrency market monitoring application available in two formats:
1. **Web Application**: Built with Streamlit for browser access
2. **Mobile APK**: Built with Kivy/KivyMD for Android devices

The application provides real-time market data visualization, technical analysis tools, portfolio management, price alert systems, advanced investment opportunity analysis, and fully automated investment execution. It integrates with the CoinGecko API to fetch live cryptocurrency data and offers intuitive interfaces for tracking and analyzing digital assets. The investment analyzer helps identify top-performing established coins and high-potential small-cap "shitcoins" based on comprehensive scoring algorithms. The auto-investor automatically executes trades on promising opportunities based on AI analysis, maintaining optimal portfolio allocation between established coins (70%) and high-risk shitcoins (30%).

## User Preferences

Preferred communication style: Simple, everyday language.
UI Design: Modern, user-friendly interface with gradients, cards, and contemporary styling.

## Project Status

**Current Status**: Complete and ready for deployment
- Full-featured cryptocurrency monitoring application
- Dual platform support (web + mobile APK) 
- Complete user authentication and data persistence
- Real exchange integration for live trading
- Comprehensive tutorial system for new users

## Recent Changes

**Personalized Investment Trend Animator (2025-08-02)**:
- Created comprehensive trend animation system with 5 visualization types
- Portfolio Growth Animation: Shows value evolution over time with manual vs AI performance
- Opportunity Bubble Map: Interactive scatter plot of investment opportunities with quadrant analysis
- Performance Race Animation: Bar race showing top performing coins over time
- Allocation Pie Animation: Dynamic portfolio allocation visualization
- Trend Summary Dashboard: Key metrics and personalized insights
- Real-time data integration with existing portfolio and investment analyzer systems
- Modern UI with gradient backgrounds and interactive controls

**UI Modernization (2025-08-02)**:
- Redesigned web interface with modern CSS styling
- Added gradient backgrounds and glass-morphism effects  
- Created contemporary dashboard with enhanced metric cards
- Updated portfolio interface with modern card layouts
- Improved navigation with icons and better UX
- Enhanced color scheme and typography
- Enhanced comprehensive tutorial system for complete beginners
  - Extremely detailed step-by-step guides that anyone can understand
  - Complete beginner's guide to cryptocurrency investing
  - In-depth portfolio management tutorials with examples
  - Technical analysis explanations for beginners
  - Exchange setup guides with security best practices
  - Interactive navigation between tutorial sections

**User Authentication System (2025-08-02)**:
- Implemented complete user registration and login system
- Secure password hashing with SHA256
- Session-based authentication with 7-day expiration
- User-specific data storage and persistence
- Demo mode for trying without registration
- Individual user portfolios, alerts, and settings
- Account settings and preferences management

**Exchange Integration (2025-08-02)**:
- Coinbase Advanced Trade API integration for live trading
- Crypto.com Exchange API integration for real portfolio sync
- Secure API credential storage per user
- Live portfolio viewing from connected exchanges
- Real market order execution with confirmation safeguards
- Connection testing and error handling
- Exchange account disconnection and management

**Portfolio Rebalancing Assistant (2025-08-02)**:
- One-click portfolio rebalancing with professional strategies
- Multiple preset strategies: Balanced, Conservative, Aggressive, DeFi-focused
- Custom allocation strategy builder with percentage validation
- Portfolio drift analysis and rebalancing recommendations
- Visual comparison charts showing current vs target allocations
- Trade calculation and execution with safety confirmations
- Rebalancing history tracking and management
- Integration with both manual and AI portfolios

## System Architecture

**Dual-Platform Architecture**:

**Web Application (Streamlit)**:
- Single-page application with multi-page navigation
- Page-based architecture with separate modules for Dashboard, Technical Analysis, Portfolio, Alerts, Investment Opportunities, and Auto-Investor
- Interactive visualizations using Plotly for charts and graphs
- Session state management for persistent data across user interactions
- Responsive layout with sidebar navigation and column-based layouts
- Automatic investment execution every 5 minutes with real-time notifications

**Mobile Application (Kivy/KivyMD)**:
- Modern bottom navigation with 4 main tabs (Home, Portfolio, Analysis, Alerts)
- Material Design 3.0 components with card-based layouts and smooth animations
- Touch-optimized interface with large tap targets and thumb-friendly navigation
- Floating action buttons for quick access to key features
- Real-time investment amount sliders with preset configurations
- One-tap auto-investment execution with visual feedback
- Horizontal scrolling stats cards and swipe gestures
- Color-coded buy/sell signals with emoji indicators
- Background threading for non-blocking API calls
- Auto-refresh every 30 seconds with smart error handling
- Modern gradient headers and visual loading states

**Data Processing Layer**: Pandas and NumPy for data manipulation and analysis
- Real-time data processing from cryptocurrency APIs
- Technical indicator calculations (SMA, EMA, RSI, MACD, Bollinger Bands)
- Portfolio position tracking and trade history management
- Alert system with multiple trigger types (price thresholds, percentage changes)
- Investment scoring algorithms with 15+ analysis factors for opportunity identification
- Automated investment execution with risk-based position sizing and allocation management

**API Integration**: CoinGecko API client with rate limiting and error handling
- RESTful API calls with session management and retry logic
- Built-in rate limiting to comply with free tier restrictions (50 requests/minute)
- Market data fetching for multiple cryptocurrencies
- Historical price data retrieval for technical analysis

**State Management**: Session-based state persistence
- Portfolio positions and trade history stored in session state
- Active and triggered alerts maintained across page navigation
- Mock trading environment with virtual cash balance starting at $10,000

**Architecture Patterns**:
- Modular utility classes for API, technical analysis, portfolio, and alerts
- Separation of concerns with dedicated page modules
- Object-oriented design for portfolio and alert management
- Functional approach for technical analysis calculations

## External Dependencies

**APIs**:
- CoinGecko API (Free Tier) - Primary data source for cryptocurrency market data, prices, and historical information
- Rate limited to approximately 50 requests per minute

**Python Libraries**:

*Web Application*:
- Streamlit - Web application framework and UI components
- Plotly (graph_objects, express) - Interactive data visualization and charting

*Mobile Application*:
- Kivy - Cross-platform application framework
- KivyMD - Material Design components for Kivy
- Buildozer - APK build tool and Android packaging

*Shared Core Libraries*:
- Pandas - Data manipulation and analysis
- NumPy - Numerical computations for technical indicators
- Requests - HTTP client for API communications
- Cython - Performance optimization for mobile builds

**Data Storage**:
- User-specific JSON file storage for persistent data
- Individual user directories under `data/users/`
- Portfolio positions, trade history, and alerts saved per user
- Session-based authentication with secure password hashing
- Demo mode uses temporary session state (non-persistent)

**Third-party Services**:
- CoinGecko API for real-time and historical cryptocurrency data
- No authentication required for basic market data access