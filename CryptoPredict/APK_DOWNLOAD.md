# 📱 Crypto Market Monitor - Mobile APK

## Download APK

Unfortunately, building APKs directly on Replit has limitations due to Android SDK requirements. However, you have several options to get the mobile app:

### Option 1: Build Locally (Recommended)

1. **Clone this project to your local machine**
2. **Install Python and required dependencies:**
   ```bash
   pip install buildozer kivy kivymd requests pandas numpy plotly cython
   ```

3. **Install Android build tools:**
   - Install Java JDK 8 or 11
   - Install Android SDK and NDK
   - Install build tools (zlib, autotools, etc.)

4. **Build the APK:**
   ```bash
   buildozer android debug
   ```

5. **Find your APK in the `bin/` folder**

### Option 2: Use GitHub Actions (Automated)

If you have a GitHub account, you can fork this repository and use GitHub Actions to automatically build the APK:

1. Fork this repository to your GitHub account
2. Go to Actions tab in your forked repository  
3. Enable GitHub Actions
4. The workflow will automatically build the APK on every commit
5. Download the APK from the Actions artifacts

### Option 3: Online APK Builders

You can use online APK building services like:
- **Buildozer Online** (if available)
- **Kivy Buildozer Cloud Services**
- **GitHub Codespaces** with build tools

## What the Mobile App Includes

🚀 **Complete Crypto Monitoring Suite:**
- Real-time market data and price tracking
- Technical analysis with RSI, MACD, moving averages
- Portfolio management with buy/sell tracking
- Price alerts system with notifications
- Investment opportunity analysis
- **Auto-investment system** with AI-powered coin selection
- Platform information for trading recommendations

📱 **Mobile-Optimized Features:**
- Touch-friendly Material Design interface
- Swipe navigation between screens
- Push-style notifications for alerts
- Auto-investment button in portfolio toolbar
- Responsive layouts for all screen sizes

🤖 **Auto-Investment System:**
- Automatically finds and invests in best opportunities
- Analyzes both established coins and high-potential shitcoins
- Shows which platforms to trade on (Binance, KuCoin, etc.)
- Configurable risk levels and investment amounts
- Real-time notifications when auto-investments are made

## App Screens

1. **Dashboard** - Market overview and trending coins
2. **Technical Analysis** - Charts and trading signals  
3. **Portfolio** - Your positions and P&L tracking
4. **Alerts** - Price notifications and triggers
5. **Investment Opportunities** - AI-powered recommendations

## System Requirements

- Android 5.0+ (API level 21)
- 50MB storage space
- Internet connection for live data
- ARM64 or x86_64 processor

## Installation Instructions

1. Download the APK file
2. Enable "Install from Unknown Sources" in Android settings
3. Open the APK file to install
4. Launch "Crypto Monitor" from your app drawer
5. Grant internet permissions when prompted

## Troubleshooting

**App won't install?**
- Check if you have enough storage space
- Enable installation from unknown sources
- Try restarting your device

**App crashes on startup?**
- Ensure you have a stable internet connection
- Clear the app data and restart
- Update to the latest Android version if possible

**API errors?**
- The app uses free CoinGecko API with rate limits
- Wait a few minutes if you see "too many requests" errors
- Check your internet connection

## Support

For technical support or feature requests:
- Open an issue in the repository
- Check the README.md for additional documentation
- Review the mobile_app.py source code for customization

---

**Note**: This is a development APK for testing purposes. Always verify cryptocurrency data with official sources before making investment decisions.