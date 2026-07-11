import sqlite3
import os
from datetime import datetime

# Get the directory where this file is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Use absolute path to avoid issues with different working directories
DB_PATH = os.path.abspath(os.path.join(BASE_DIR, '..', 'escom_system.db'))

def get_connection():
    """Get database connection with proper error handling"""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        print(f"Database connection error: {e}")
        raise

def init_db():
    """Initialize database with tables and seed data"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Create Users table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
        ''')
        
        # Create Faults table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS faults (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reporter_id INTEGER,
            fault_type TEXT NOT NULL,
            description TEXT,
            address TEXT,
            location_lat REAL,
            location_long REAL,
            status TEXT DEFAULT 'Pending',
            priority TEXT DEFAULT 'Medium',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (reporter_id) REFERENCES users(id)
        )
        ''')
        
        # Create Assignments table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fault_id INTEGER UNIQUE,
            technician_id INTEGER,
            assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            technician_notes TEXT,
            FOREIGN KEY (fault_id) REFERENCES faults(id),
            FOREIGN KEY (technician_id) REFERENCES users(id)
        )
        ''')
        
        # Create technician availability table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS technician_availability (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            technician_id INTEGER UNIQUE,
            is_available BOOLEAN DEFAULT 1,
            current_load INTEGER DEFAULT 0,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (technician_id) REFERENCES users(id)
        )
        ''')
        
        # Add seed data if empty
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            import hashlib
            def hash_password(password):
                return hashlib.sha256(password.encode()).hexdigest()
            
            users_data = [
                ('admin', 'admin123', 'Admin'),
                ('tech1', 'tech123', 'Technician'),
                ('tech2', 'tech123', 'Technician'),
                ('user1', 'user123', 'Customer'),
                ('user2', 'user123', 'Customer')
            ]
            
            for username, password, role in users_data:
                password_hash = hash_password(password)
                cursor.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    (username, password_hash, role)
                )
                
                user_id = cursor.lastrowid
                if role == 'Technician':
                    cursor.execute(
                        "INSERT INTO technician_availability (technician_id) VALUES (?)",
                        (user_id,)
                    )
        
        # Seed some sample faults
        cursor.execute("SELECT COUNT(*) FROM faults")
        if cursor.fetchone()[0] == 0:
            cursor.execute("SELECT id FROM users WHERE role = 'Customer' LIMIT 1")
            result = cursor.fetchone()
            if result:
                customer_id = result['id']
                
                sample_faults = [
                    ('Power Outage', 'No power in the entire neighborhood', '123 Main St', 'Pending'),
                    ('Fallen Pole', 'Electric pole down after storm', '456 Oak Ave', 'Pending'),
                    ('Broken Wire', 'Sparkling wire hanging low', '789 Pine Rd', 'Pending'),
                ]
                
                for fault_type, desc, address, status in sample_faults:
                    cursor.execute('''
                        INSERT INTO faults (reporter_id, fault_type, description, address, status)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (customer_id, fault_type, desc, address, status))
        
        conn.commit()
        print(f"Database initialized successfully at: {DB_PATH}")
        
    except sqlite3.Error as e:
        print(f"Database initialization error: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    init_db()
