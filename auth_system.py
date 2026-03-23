"""
Authentication System for News Analytics Dashboard
Simple but secure user authentication with session management
"""
import hashlib
import json
import os
from datetime import datetime
from typing import Optional, Dict

class AuthenticationManager:
    """Manages user authentication and sessions"""
    
    def __init__(self, users_file: str = "users.json"):
        self.users_file = users_file
        self.users = self._load_users()
        
    def _load_users(self) -> Dict:
        """Load users from file or create default admin"""
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        
        # Create default admin user
        default_users = {
            "admin": {
                "password": self._hash_password("admin123"),
                "name": "Administrator",
                "email": "admin@newsanalytics.com",
                "role": "admin",
                "created_at": datetime.now().isoformat()
            },
            "demo": {
                "password": self._hash_password("demo123"),
                "name": "Demo User",
                "email": "demo@newsanalytics.com",
                "role": "user",
                "created_at": datetime.now().isoformat()
            }
        }
        self._save_users(default_users)
        return default_users
    
    def _save_users(self, users: Dict):
        """Save users to file"""
        try:
            with open(self.users_file, 'w') as f:
                json.dump(users, f, indent=2)
        except Exception as e:
            print(f"Error saving users: {e}")
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate user and return user info if successful"""
        if username in self.users:
            hashed_password = self._hash_password(password)
            if self.users[username]['password'] == hashed_password:
                # Return user info (without password)
                user_info = self.users[username].copy()
                user_info.pop('password')
                user_info['username'] = username
                user_info['last_login'] = datetime.now().isoformat()
                return user_info
        return None
    
    def register_user(self, username: str, password: str, name: str, email: str, role: str = "user") -> bool:
        """Register a new user"""
        if username in self.users:
            return False
        
        self.users[username] = {
            "password": self._hash_password(password),
            "name": name,
            "email": email,
            "role": role,
            "created_at": datetime.now().isoformat()
        }
        self._save_users(self.users)
        return True
    
    def change_password(self, username: str, old_password: str, new_password: str) -> bool:
        """Change user password"""
        if self.authenticate(username, old_password):
            self.users[username]['password'] = self._hash_password(new_password)
            self._save_users(self.users)
            return True
        return False
    
    def get_all_users(self) -> Dict:
        """Get all users (without passwords)"""
        users_info = {}
        for username, data in self.users.items():
            user_data = data.copy()
            user_data.pop('password')
            user_data['username'] = username
            users_info[username] = user_data
        return users_info
    
    def delete_user(self, username: str) -> bool:
        """Delete a user"""
        if username in self.users and username != "admin":  # Protect admin account
            del self.users[username]
            self._save_users(self.users)
            return True
        return False
    
    def update_user(self, username: str, name: str = None, email: str = None, role: str = None) -> bool:
        """Update user information"""
        if username in self.users:
            if name:
                self.users[username]['name'] = name
            if email:
                self.users[username]['email'] = email
            if role:
                self.users[username]['role'] = role
            self._save_users(self.users)
            return True
        return False


# Activity Logger
class ActivityLogger:
    """Log user activities"""
    
    def __init__(self, log_file: str = "activity_log.json"):
        self.log_file = log_file
        self.logs = self._load_logs()
    
    def _load_logs(self) -> list:
        """Load logs from file"""
        if os.path.exists(self.log_file):
            try:
                with open(self.log_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return []
    
    def _save_logs(self):
        """Save logs to file"""
        try:
            # Keep only last 1000 logs
            if len(self.logs) > 1000:
                self.logs = self.logs[-1000:]
            
            with open(self.log_file, 'w') as f:
                json.dump(self.logs, f, indent=2)
        except Exception as e:
            print(f"Error saving logs: {e}")
    
    def log_activity(self, username: str, activity: str, details: str = ""):
        """Log user activity"""
        log_entry = {
            "username": username,
            "activity": activity,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.logs.append(log_entry)
        self._save_logs()
    
    def get_user_activity(self, username: str, limit: int = 50) -> list:
        """Get activity logs for a specific user"""
        user_logs = [log for log in self.logs if log['username'] == username]
        return user_logs[-limit:]
    
    def get_recent_activity(self, limit: int = 100) -> list:
        """Get recent activity across all users"""
        return self.logs[-limit:]


# Session Manager
class SessionManager:
    """Manage user sessions"""
    
    def __init__(self):
        self.sessions = {}
    
    def create_session(self, username: str, user_info: Dict) -> str:
        """Create a new session"""
        session_id = hashlib.sha256(f"{username}{datetime.now()}".encode()).hexdigest()
        self.sessions[session_id] = {
            "username": username,
            "user_info": user_info,
            "created_at": datetime.now().isoformat(),
            "last_active": datetime.now().isoformat()
        }
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get session information"""
        if session_id in self.sessions:
            self.sessions[session_id]['last_active'] = datetime.now().isoformat()
            return self.sessions[session_id]
        return None
    
    def delete_session(self, session_id: str):
        """Delete a session (logout)"""
        if session_id in self.sessions:
            del self.sessions[session_id]
    
    def cleanup_old_sessions(self, max_age_hours: int = 24):
        """Remove old sessions"""
        now = datetime.now()
        to_remove = []
        
        for session_id, session_data in self.sessions.items():
            created_at = datetime.fromisoformat(session_data['created_at'])
            age_hours = (now - created_at).total_seconds() / 3600
            
            if age_hours > max_age_hours:
                to_remove.append(session_id)
        
        for session_id in to_remove:
            del self.sessions[session_id]


# Quick test
if __name__ == "__main__":
    # Test authentication
    auth = AuthenticationManager()
    
    print("Testing Authentication System\n")
    
    # Test login
    print("1. Testing login with admin/admin123:")
    user = auth.authenticate("admin", "admin123")
    if user:
        print(f"   ✅ Login successful: {user['name']}")
    else:
        print("   ❌ Login failed")
    
    # Test wrong password
    print("\n2. Testing wrong password:")
    user = auth.authenticate("admin", "wrongpassword")
    if user:
        print("   ❌ Should have failed")
    else:
        print("   ✅ Correctly rejected")
    
    # Test registration
    print("\n3. Testing user registration:")
    success = auth.register_user("testuser", "test123", "Test User", "test@example.com")
    if success:
        print("   ✅ User registered")
    else:
        print("   ❌ Registration failed")
    
    # Test activity logging
    print("\n4. Testing activity logging:")
    logger = ActivityLogger()
    logger.log_activity("admin", "login", "Successful login")
    logger.log_activity("admin", "scrape_news", "Scraped 50 articles")
    print("   ✅ Activities logged")
    
    print("\n5. Default users created:")
    print("   Username: admin | Password: admin123")
    print("   Username: demo  | Password: demo123")
    
    print("\n✅ Authentication system ready!")