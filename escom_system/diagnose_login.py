import sys
import os
import sqlite3

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    from database import get_connection, DB_PATH
    from auth import login
    print(f"Checking database at: {os.path.abspath(DB_PATH)}")
    
    if not os.path.exists(DB_PATH):
        print("CRITICAL: Database file does not exist!")
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT username, role FROM users")
        users = cursor.fetchall()
        print(f"Found {len(users)} users in database:")
        for u in users:
            print(f" - {u[0]} ({u[1]})")
        conn.close()
        
    print("\nTesting login logic for 'admin'...")
    result = login('admin', 'admin123')
    if result:
        print("SUCCESS: Login logic works correctly.")
    else:
        print("FAILURE: Login logic failed to find user.")
        
except Exception as e:
    print(f"ERROR during diagnostics: {e}")

print("\nPress Enter to exit...")
input()
