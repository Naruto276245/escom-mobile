import hashlib
from database import get_connection

class Session:
    _instance = None
    user = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Session, cls).__new__(cls)
        return cls._instance

    def set_user(self, user_data):
        self.user = user_data

    def clear(self):
        self.user = None
        
    def is_authenticated(self):
        return self.user is not None
        
    def get_role(self):
        return self.user.get('role') if self.user else None

def hash_password(password):
    """Hash password using SHA256 (for demo purposes)"""
    return hashlib.sha256(password.encode()).hexdigest()

def login(username, password):
    """Authenticate user with hashed password"""
    conn = get_connection()
    cursor = conn.cursor()
    
    password_hash = hash_password(password)
    cursor.execute(
        "SELECT id, username, role FROM users WHERE username = ? AND password_hash = ? AND is_active = 1",
        (username, password_hash)
    )
    user = cursor.fetchone()
    conn.close()
    
    if user:
        user_dict = {
            'id': user['id'], 
            'username': user['username'], 
            'role': user['role']
        }
        Session().set_user(user_dict)
        return user_dict
    return None

def get_current_user():
    """Get the currently logged in user"""
    session = Session()
    return session.user

def logout():
    """Log out the current user"""
    Session().clear()
