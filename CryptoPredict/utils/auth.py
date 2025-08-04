import streamlit as st
import hashlib
import json
import os
from datetime import datetime, timedelta
import uuid

class AuthManager:
    def __init__(self):
        self.users_file = "data/users.json"
        self.sessions_file = "data/sessions.json"
        self.user_data_dir = "data/users"
        self.ensure_data_directories()
    
    def ensure_data_directories(self):
        """Create necessary directories for user data"""
        os.makedirs("data", exist_ok=True)
        os.makedirs(self.user_data_dir, exist_ok=True)
        
        # Initialize empty files if they don't exist
        if not os.path.exists(self.users_file):
            with open(self.users_file, 'w') as f:
                json.dump({}, f)
        
        if not os.path.exists(self.sessions_file):
            with open(self.sessions_file, 'w') as f:
                json.dump({}, f)
    
    def hash_password(self, password: str) -> str:
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def load_users(self) -> dict:
        """Load users from file"""
        try:
            with open(self.users_file, 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def save_users(self, users: dict):
        """Save users to file"""
        with open(self.users_file, 'w') as f:
            json.dump(users, f, indent=2)
    
    def load_sessions(self) -> dict:
        """Load active sessions"""
        try:
            with open(self.sessions_file, 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def save_sessions(self, sessions: dict):
        """Save sessions to file"""
        with open(self.sessions_file, 'w') as f:
            json.dump(sessions, f, indent=2)
    
    def register_user(self, username: str, email: str, password: str) -> dict:
        """Register a new user"""
        users = self.load_users()
        
        # Check if user already exists
        if username in users or any(user.get('email') == email for user in users.values()):
            return {"success": False, "message": "Username or email already exists"}
        
        # Create user
        user_data = {
            "username": username,
            "email": email,
            "password_hash": self.hash_password(password),
            "created_at": datetime.now().isoformat(),
            "last_login": None,
            "preferences": {
                "selected_coins": ["bitcoin", "ethereum", "cardano"],
                "auto_refresh": True,
                "theme": "light"
            }
        }
        
        users[username] = user_data
        self.save_users(users)
        
        # Create user data directory
        user_dir = os.path.join(self.user_data_dir, username)
        os.makedirs(user_dir, exist_ok=True)
        
        # Initialize user's portfolio and data files
        self.initialize_user_data(username)
        
        return {"success": True, "message": "User registered successfully"}
    
    def authenticate_user(self, username: str, password: str) -> dict:
        """Authenticate user login"""
        users = self.load_users()
        
        if username not in users:
            return {"success": False, "message": "User not found"}
        
        user = users[username]
        if user["password_hash"] != self.hash_password(password):
            return {"success": False, "message": "Invalid password"}
        
        # Update last login
        user["last_login"] = datetime.now().isoformat()
        users[username] = user
        self.save_users(users)
        
        # Create session
        session_id = str(uuid.uuid4())
        sessions = self.load_sessions()
        sessions[session_id] = {
            "username": username,
            "created_at": datetime.now().isoformat(),
            "expires_at": (datetime.now() + timedelta(days=7)).isoformat()
        }
        self.save_sessions(sessions)
        
        return {
            "success": True, 
            "message": "Login successful",
            "session_id": session_id,
            "user": user
        }
    
    def validate_session(self, session_id: str) -> dict:
        """Validate if session is still active"""
        if not session_id:
            return {"valid": False, "message": "No session ID"}
        
        sessions = self.load_sessions()
        if session_id not in sessions:
            return {"valid": False, "message": "Session not found"}
        
        session = sessions[session_id]
        expires_at = datetime.fromisoformat(session["expires_at"])
        
        if datetime.now() > expires_at:
            # Session expired
            del sessions[session_id]
            self.save_sessions(sessions)
            return {"valid": False, "message": "Session expired"}
        
        return {"valid": True, "username": session["username"]}
    
    def logout_user(self, session_id: str):
        """Logout user by removing session"""
        sessions = self.load_sessions()
        if session_id in sessions:
            del sessions[session_id]
            self.save_sessions(sessions)
    
    def get_user_data_path(self, username: str) -> str:
        """Get path to user's data directory"""
        return os.path.join(self.user_data_dir, username)
    
    def initialize_user_data(self, username: str):
        """Initialize user's portfolio and settings files"""
        user_dir = self.get_user_data_path(username)
        
        # Portfolio data
        portfolio_file = os.path.join(user_dir, "portfolio.json")
        if not os.path.exists(portfolio_file):
            portfolio_data = {
                "cash_balance": 10000.0,
                "manual_positions": {},
                "ai_positions": {},
                "trade_history": [],
                "watchlist": []
            }
            with open(portfolio_file, 'w') as f:
                json.dump(portfolio_data, f, indent=2)
        
        # Alerts data
        alerts_file = os.path.join(user_dir, "alerts.json")
        if not os.path.exists(alerts_file):
            alerts_data = {
                "active_alerts": [],
                "triggered_alerts": []
            }
            with open(alerts_file, 'w') as f:
                json.dump(alerts_data, f, indent=2)
        
        # Auto-investor settings
        auto_investor_file = os.path.join(user_dir, "auto_investor.json")
        if not os.path.exists(auto_investor_file):
            auto_investor_data = {
                "established_coin_amount": 1000,
                "shitcoin_amount": 500,
                "max_positions": 20,
                "investment_cooldown_hours": 0.083,  # 5 minutes
                "shitcoin_allocation": 0.3,
                "min_score_threshold": 6.0,
                "shitcoin_min_score": 7.0,
                "last_investment_check": None
            }
            with open(auto_investor_file, 'w') as f:
                json.dump(auto_investor_data, f, indent=2)
    
    def save_user_portfolio(self, username: str, portfolio_data: dict):
        """Save user's portfolio data"""
        user_dir = self.get_user_data_path(username)
        portfolio_file = os.path.join(user_dir, "portfolio.json")
        
        with open(portfolio_file, 'w') as f:
            json.dump(portfolio_data, f, indent=2, default=str)
    
    def load_user_portfolio(self, username: str) -> dict:
        """Load user's portfolio data"""
        user_dir = self.get_user_data_path(username)
        portfolio_file = os.path.join(user_dir, "portfolio.json")
        
        try:
            with open(portfolio_file, 'r') as f:
                return json.load(f)
        except:
            # Initialize if file doesn't exist
            self.initialize_user_data(username)
            with open(portfolio_file, 'r') as f:
                return json.load(f)
    
    def save_user_alerts(self, username: str, alerts_data: dict):
        """Save user's alerts data"""
        user_dir = self.get_user_data_path(username)
        alerts_file = os.path.join(user_dir, "alerts.json")
        
        with open(alerts_file, 'w') as f:
            json.dump(alerts_data, f, indent=2, default=str)
    
    def load_user_alerts(self, username: str) -> dict:
        """Load user's alerts data"""
        user_dir = self.get_user_data_path(username)
        alerts_file = os.path.join(user_dir, "alerts.json")
        
        try:
            with open(alerts_file, 'r') as f:
                return json.load(f)
        except:
            self.initialize_user_data(username)
            with open(alerts_file, 'r') as f:
                return json.load(f)
    
    def save_user_auto_investor_settings(self, username: str, settings: dict):
        """Save user's auto-investor settings"""
        user_dir = self.get_user_data_path(username)
        settings_file = os.path.join(user_dir, "auto_investor.json")
        
        with open(settings_file, 'w') as f:
            json.dump(settings, f, indent=2, default=str)
    
    def load_user_auto_investor_settings(self, username: str) -> dict:
        """Load user's auto-investor settings"""
        user_dir = self.get_user_data_path(username)
        settings_file = os.path.join(user_dir, "auto_investor.json")
        
        try:
            with open(settings_file, 'r') as f:
                return json.load(f)
        except:
            self.initialize_user_data(username)
            with open(settings_file, 'r') as f:
                return json.load(f)
    
    def update_user_preferences(self, username: str, preferences: dict):
        """Update user preferences"""
        users = self.load_users()
        if username in users:
            users[username]["preferences"].update(preferences)
            self.save_users(users)
    
    def get_user_preferences(self, username: str) -> dict:
        """Get user preferences"""
        users = self.load_users()
        if username in users:
            return users[username].get("preferences", {})
        return {}

def show_auth_interface():
    """Show authentication interface"""
    auth_manager = AuthManager()
    
    # Check if user is already logged in
    if 'session_id' in st.session_state:
        session_validation = auth_manager.validate_session(st.session_state.session_id)
        if session_validation["valid"]:
            show_user_dashboard(session_validation["username"], auth_manager)
            return session_validation["username"]
        else:
            # Session expired or invalid
            del st.session_state.session_id
            st.rerun()
    
    # Show login/register interface
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(139, 92, 246, 0.15) 100%);
        border-radius: 20px;
        padding: 3rem 2rem;
        margin: 2rem auto;
        max-width: 500px;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.2);
        backdrop-filter: blur(10px);
    ">
        <h1 style="margin: 0 0 1rem 0; color: #1f2937; font-weight: 700; font-size: 2.5rem;">
            🔐 Crypto Market Monitor
        </h1>
        <p style="margin: 0; color: #6b7280; font-size: 1.1rem;">
            Sign in to save your portfolio, settings, and trading history
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Login/Register tabs
    tab1, tab2 = st.tabs(["🔑 Sign In", "📝 Sign Up"])
    
    with tab1:
        show_login_form(auth_manager)
    
    with tab2:
        show_register_form(auth_manager)
    
    return None

def show_login_form(auth_manager):
    """Show login form"""
    st.markdown("### 🔑 Sign In to Your Account")
    
    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            login_button = st.form_submit_button("Sign In", type="primary", use_container_width=True)
        with col2:
            demo_button = st.form_submit_button("Try Demo", use_container_width=True)
        
        if login_button:
            if username and password:
                result = auth_manager.authenticate_user(username, password)
                if result["success"]:
                    st.session_state.session_id = result["session_id"]
                    st.session_state.username = username
                    st.success("Welcome back! Redirecting...")
                    st.rerun()
                else:
                    st.error(result["message"])
            else:
                st.error("Please fill in all fields")
        
        if demo_button:
            # Create demo session without saving
            st.session_state.demo_mode = True
            st.success("Welcome to demo mode! Your data won't be saved.")
            st.rerun()

def show_register_form(auth_manager):
    """Show registration form"""
    st.markdown("### 📝 Create New Account")
    
    with st.form("register_form"):
        username = st.text_input("Username", placeholder="Choose a unique username")
        email = st.text_input("Email", placeholder="Enter your email address")
        password = st.text_input("Password", type="password", placeholder="Create a secure password")
        confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
        
        agree_terms = st.checkbox("I agree to the Terms of Service and Privacy Policy")
        
        register_button = st.form_submit_button("Create Account", type="primary", use_container_width=True)
        
        if register_button:
            if not all([username, email, password, confirm_password]):
                st.error("Please fill in all fields")
            elif password != confirm_password:
                st.error("Passwords do not match")
            elif len(password) < 6:
                st.error("Password must be at least 6 characters long")
            elif not agree_terms:
                st.error("Please agree to the Terms of Service")
            else:
                result = auth_manager.register_user(username, email, password)
                if result["success"]:
                    st.success("Account created successfully! Please sign in.")
                else:
                    st.error(result["message"])

def show_user_dashboard(username, auth_manager):
    """Show user dashboard with account info"""
    users = auth_manager.load_users()
    user = users.get(username, {})
    
    # User info in sidebar
    with st.sidebar:
        st.markdown("---")
        st.markdown("### 👤 Account")
        st.markdown(f"**Welcome, {username}!**")
        
        # Last login info
        if user.get("last_login"):
            last_login = datetime.fromisoformat(user["last_login"])
            st.markdown(f"Last login: {last_login.strftime('%Y-%m-%d %H:%M')}")
        
        # Account actions
        if st.button("⚙️ Account Settings"):
            show_account_settings(username, auth_manager)
        
        if st.button("🚪 Sign Out"):
            auth_manager.logout_user(st.session_state.session_id)
            del st.session_state.session_id
            if 'username' in st.session_state:
                del st.session_state.username
            st.success("Signed out successfully")
            st.rerun()

def show_account_settings(username, auth_manager):
    """Show account settings modal"""
    st.markdown("### ⚙️ Account Settings")
    
    users = auth_manager.load_users()
    user = users.get(username, {})
    preferences = user.get("preferences", {})
    
    # User preferences
    with st.form("preferences_form"):
        st.markdown("#### 🎨 Display Preferences")
        
        selected_coins = st.multiselect(
            "Default cryptocurrencies to monitor:",
            ["bitcoin", "ethereum", "cardano", "solana", "chainlink", "polkadot", "binancecoin", "ripple", "dogecoin", "litecoin"],
            default=preferences.get("selected_coins", ["bitcoin", "ethereum", "cardano"])
        )
        
        auto_refresh = st.checkbox(
            "Auto-refresh data every 30 seconds",
            value=preferences.get("auto_refresh", True)
        )
        
        theme = st.selectbox(
            "Theme preference:",
            ["light", "dark"],
            index=0 if preferences.get("theme", "light") == "light" else 1
        )
        
        save_preferences = st.form_submit_button("Save Preferences", type="primary")
        
        if save_preferences:
            new_preferences = {
                "selected_coins": selected_coins,
                "auto_refresh": auto_refresh,
                "theme": theme
            }
            auth_manager.update_user_preferences(username, new_preferences)
            st.success("Preferences updated successfully!")
    
    # Account information
    st.markdown("#### 📊 Account Information")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"**Username:** {username}")
        st.markdown(f"**Email:** {user.get('email', 'N/A')}")
    
    with col2:
        created_at = datetime.fromisoformat(user.get('created_at', datetime.now().isoformat()))
        st.markdown(f"**Member since:** {created_at.strftime('%Y-%m-%d')}")
        
        last_login = user.get('last_login')
        if last_login:
            last_login_dt = datetime.fromisoformat(last_login)
            st.markdown(f"**Last login:** {last_login_dt.strftime('%Y-%m-%d %H:%M')}")