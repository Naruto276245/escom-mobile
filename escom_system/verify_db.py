import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'escom_system.db')

def verify():
    if not os.path.exists(DB_PATH):
        print(f"Database file not found at {DB_PATH}")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("Checking users table...")
    try:
        cursor.execute("SELECT id, username, password, role FROM users")
        users = cursor.fetchall()
        if not users:
            print("Users table is empty!")
        for user in users:
            print(f"ID: {user[0]}, Username: {user[1]}, Password: {user[2]}, Role: {user[3]}")
    except Exception as e:
        print(f"Error reading users table: {e}")
        
    conn.close()

if __name__ == "__main__":
    verify()
