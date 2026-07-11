# verify_system.py
import sys
import os
import sqlite3

def verify_system():
    print("=" * 50)
    print("ESCOM System Verification")
    print("=" * 50)
    
    # Check Python version
    print(f"Python version: {sys.version}")
    
    # Check database
    from src.database import DB_PATH, get_connection, init_db
    
    print(f"\nDatabase path: {DB_PATH}")
    if os.path.exists(DB_PATH):
        print("✅ Database file exists")
    else:
        print("❌ Database file not found")
        
    try:
        # Initialize database
        init_db()
        print("✅ Database initialized successfully")
        
        # Check connection
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check users
        cursor.execute("SELECT COUNT(*) FROM users")
        count = cursor.fetchone()[0]
        print(f"✅ Found {count} users in database")
        
        # Check tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print(f"✅ Tables found: {', '.join([t[0] for t in tables])}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False
    
    # Try importing UI modules
    try:
        from PyQt6.QtWidgets import QApplication
        print("✅ PyQt6 imported successfully")
    except ImportError as e:
        print(f"❌ PyQt6 import error: {e}")
        return False
    
    # Try importing app modules
    try:
        from src.ui.login import LoginWindow
        from src.ui.customer import CustomerDashboard
        from src.ui.technician import TechnicianDashboard
        from src.ui.admin import AdminDashboard
        print("✅ All UI modules imported successfully")
    except ImportError as e:
        print(f"❌ UI module import error: {e}")
        return False
    
    print("\n✅ System verification complete!")
    return True

if __name__ == "__main__":
    verify_system()