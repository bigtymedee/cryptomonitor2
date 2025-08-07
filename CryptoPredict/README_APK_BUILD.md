# Building Crypto Monitor Mobile APK
Please don't skip this part

This guide explains how to build an APK file from the Crypto Monitor application for Android devices.

## Prerequisites

Before building the APK, you'll need:

1. **Linux environment** (Ubuntu 18.04+ recommended)
2. **Python 3.8+** installed
3. **Java JDK 8** (OpenJDK 8)
4. **Android SDK and NDK**
5. **Git**

## Installation Steps

### 1. Install System Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install basic dependencies
sudo apt install -y python3 python3-pip python3-venv git unzip

# Install Java 8 (required for Android builds)
sudo apt install -y openjdk-8-jdk

# Install build tools
sudo apt install -y build-essential libssl-dev libffi-dev python3-dev

# Install Android build dependencies
sudo apt install -y autoconf automake libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
```

### 2. Set Up Java Environment

```bash
# Set JAVA_HOME
export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64
echo 'export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64' >> ~/.bashrc
source ~/.bashrc
```

### 3. Install Python Dependencies

```bash
# Create virtual environment
python3 -m venv crypto_monitor_env
source crypto_monitor_env/bin/activate

# Install app dependencies
pip install --upgrade pip
pip install kivy kivymd buildozer cython requests pandas numpy plotly
```

### 4. Configure Buildozer

The `buildozer.spec` file is already configured, but you may want to customize:

- **App name**: Change `title = Crypto Monitor` in the `[app]` section
- **Package name**: Modify `package.name = cryptomonitor`
- **Version**: Update `version = 0.1` as needed
- **Permissions**: Current permissions include INTERNET access for API calls

### 5. Initialize Buildozer

```bash
# Navigate to project directory
cd /path/to/crypto-monitor

# Initialize buildozer (first time only)
buildozer android debug init
```

### 6. Build APK

```bash
# Build debug APK (first build will take 30-60 minutes)
buildozer android debug

# For release APK (requires signing keys)
# buildozer android release
```

### 7. Find Your APK

After successful build, the APK will be located at:
```
./bin/cryptomonitor-0.1-arm64-v8a_armeabi-v7a-debug.apk
```

## Troubleshooting

### Common Issues

1. **Java Version Conflicts**
   ```bash
   # Check Java version
   java -version
   # Should show OpenJDK 8
   
   # If wrong version, set alternatives
   sudo update-alternatives --config java
   ```

2. **NDK Download Issues**
   ```bash
   # Clean and retry
   buildozer android clean
   buildozer android debug
   ```

3. **Permission Denied Errors**
   ```bash
   # Fix permissions
   chmod +x ~/.buildozer/android/platform/android-ndk-*/build/tools/make_standalone_toolchain.py
   ```

4. **Memory Issues**
   ```bash
   # Increase build memory
   export GRADLE_OPTS="-Xmx4096m -Dorg.gradle.jvmargs='-Xmx4096m'"
   ```

### Build Environment Variables

```bash
# Essential environment variables
export ANDROIDSDK="$HOME/.buildozer/android/platform/android-sdk"
export ANDROIDNDK="$HOME/.buildozer/android/platform/android-ndk-r25b"
export ANDROIDAPI="33"
export NDKAPI="21"
export JAVA_HOME="/usr/lib/jvm/java-8-openjdk-amd64"
```

## Testing the APK

1. **Enable Developer Mode** on your Android device:
   - Go to Settings > About Phone
   - Tap "Build Number" 7 times
   - Go to Settings > Developer Options
   - Enable "USB Debugging"

2. **Install APK**:
   ```bash
   # Via ADB
   adb install bin/cryptomonitor-0.1-arm64-v8a_armeabi-v7a-debug.apk
   
   # Or transfer APK to device and install manually
   ```

3. **Test Functionality**:
   - Open the app on your device
   - Test internet connectivity for market data
   - Verify all screens load properly
   - Test portfolio and alerts features

## App Features

The mobile APK includes all features from the web version:

### 📊 Dashboard
- Real-time cryptocurrency prices
- Market overview with sentiment analysis
- Quick trading signals (BUY/SELL/HOLD)
- Market cap and volume data

### 🔍 Technical Analysis
- RSI, MACD, Moving Averages
- Trading signal generation
- Multi-timeframe analysis
- Support/resistance levels

### 💼 Portfolio Management
- Virtual trading with $10,000 starting balance
- Buy/sell order execution
- Position tracking with P&L
- Trade history

### 🔔 Price Alerts
- Set price and percentage change alerts
- Real-time alert checking
- Triggered alerts history
- Multiple alert types

## Security Notes

- The app uses the free CoinGecko API (rate limited)
- No personal data is stored on external servers
- Portfolio data is local to the device
- Internet permission required for market data

## Performance Tips

- First app launch may take a few seconds to initialize
- Market data refreshes every 30 seconds when auto-refresh is enabled
- Consider reducing refresh frequency on limited data plans
- Portfolio calculations happen locally for better performance

## Advanced Configuration

### Custom App Icon

1. Create a 512x512 PNG icon named `icon.png`
2. Update buildozer.spec: `icon.filename = %(source.dir)s/icon.png`

### App Signing (Release)

1. Generate keystore:
   ```bash
   keytool -genkey -v -keystore my-release-key.keystore -alias alias_name -keyalg RSA -keysize 2048 -validity 10000
   ```

2. Update buildozer.spec with signing configuration

3. Build release APK:
   ```bash
   buildozer android release
   ```

## Build Time Expectations

- **First build**: 45-90 minutes (downloads Android SDK/NDK)
- **Subsequent builds**: 5-15 minutes
- **Clean builds**: 20-30 minutes

## File Size

- **Debug APK**: ~50-80 MB
- **Release APK**: ~30-50 MB (after optimization)

The APK size includes the Python runtime, all dependencies, and app assets.
