import os
import sys

# Create directories
os.makedirs('src', exist_ok=True)
os.makedirs('src/ui', exist_ok=True)
os.makedirs('assets', exist_ok=True)

# File: requirements.txt
with open('requirements.txt', 'w') as f:
    f.write('PyQt6==6.6.1\n')

# File: run.py
with open('run.py', 'w') as f:
    f.write('''import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Run the application
if __name__ == "__main__":
    from main import main
    main()
''')

# File: src/database.py
with open('src/database.py', 'w') as f:
    f.write('''import sqlite3
import os
from datetime import datetime

# Get the directory where this file is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '..', 'escom_system.db')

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
''')

# File: src/auth.py
with open('src/auth.py', 'w') as f:
    f.write('''import hashlib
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
''')

# File: src/main.py
with open('src/main.py', 'w') as f:
    f.write('''import sys
import traceback
from PyQt6.QtWidgets import QApplication, QMainWindow, QStackedWidget, QWidget, QVBoxLayout, QPushButton, QMessageBox, QHBoxLayout, QLabel
from PyQt6.QtCore import Qt
from database import init_db, DB_PATH
from ui.login import LoginWindow
from ui.customer import CustomerDashboard
from ui.technician import TechnicianDashboard
from ui.admin import AdminDashboard
from auth import Session

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ESCOM Fault Reporting & Response System")
        self.setMinimumSize(900, 700)
        
        self.central_widget = QStackedWidget()
        self.setCentralWidget(self.central_widget)
        
        # Initialize Login Window
        self.login_window = LoginWindow()
        self.login_window.login_success.connect(self.on_login_success)
        self.central_widget.addWidget(self.login_window)
        
        self.dashboard_wrapper = None
        self.show_login()

    def show_login(self):
        self.central_widget.setCurrentWidget(self.login_window)

    def on_login_success(self, user):
        try:
            role = user.get('role')
            username = user.get('username')
            
            if role == 'Customer':
                self.dashboard = CustomerDashboard()
            elif role == 'Technician':
                self.dashboard = TechnicianDashboard()
            elif role == 'Admin':
                self.dashboard = AdminDashboard()
            else:
                QMessageBox.warning(self, "Error", f"Unknown role: {role}")
                return

            # Create wrapper with logout button
            self.dashboard_wrapper = QWidget()
            layout = QVBoxLayout()
            layout.setContentsMargins(10, 10, 10, 10)
            
            # Top bar with user info and logout
            top_bar = QWidget()
            top_layout = QHBoxLayout()
            top_layout.setContentsMargins(0, 0, 0, 0)
            
            user_label = QLabel(f"👤 {username} ({role})")
            user_label.setStyleSheet("font-weight: bold; font-size: 14px;")
            
            logout_btn = QPushButton("🚪 Logout")
            logout_btn.setFixedWidth(100)
            logout_btn.setStyleSheet("""
                QPushButton {
                    background-color: #dc3545;
                    padding: 8px;
                }
                QPushButton:hover {
                    background-color: #c82333;
                }
            """)
            logout_btn.clicked.connect(self.logout)
            
            top_layout.addWidget(user_label)
            top_layout.addStretch()
            top_layout.addWidget(logout_btn)
            top_bar.setLayout(top_layout)
            
            layout.addWidget(top_bar)
            layout.addWidget(self.dashboard)
            self.dashboard_wrapper.setLayout(layout)
            
            self.central_widget.addWidget(self.dashboard_wrapper)
            self.central_widget.setCurrentWidget(self.dashboard_wrapper)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load dashboard: {str(e)}")
            print(traceback.format_exc())

    def logout(self):
        Session().clear()
        # Remove old dashboard wrapper
        if self.dashboard_wrapper:
            self.central_widget.removeWidget(self.dashboard_wrapper)
            self.dashboard_wrapper.deleteLater()
            self.dashboard_wrapper = None
        self.show_login()

def main():
    try:
        # Initialize database
        print(f"Initializing database at: {DB_PATH}")
        init_db()
        
        app = QApplication(sys.argv)
        
        # Enhanced application styling
        app.setStyleSheet("""
            QMainWindow { 
                background-color: #f0f2f5; 
            }
            QPushButton { 
                padding: 8px 16px; 
                background-color: #0066cc; 
                color: white; 
                border: none; 
                border-radius: 4px; 
                font-weight: bold;
            }
            QPushButton:hover { 
                background-color: #0052a3; 
            }
            QPushButton:pressed {
                background-color: #003d7a;
            }
            QLineEdit, QTextEdit, QComboBox { 
                padding: 8px; 
                border: 1px solid #d1d5db; 
                border-radius: 4px; 
                background-color: white;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                border-color: #0066cc;
                outline: none;
            }
            QTableWidget { 
                background-color: white; 
                gridline-color: #e5e7eb;
                border: 1px solid #d1d5db;
                border-radius: 4px;
            }
            QHeaderView::section { 
                background-color: #f3f4f6; 
                padding: 8px; 
                border: 1px solid #d1d5db;
                font-weight: bold;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QLabel {
                color: #1f2937;
            }
            QComboBox {
                padding: 8px;
            }
        """)
        
        window = MainWindow()
        window.show()
        sys.exit(app.exec())
        
    except Exception as e:
        print(f"Fatal error: {e}")
        print(traceback.format_exc())
        sys.exit(1)

if __name__ == "__main__":
    main()
''')

# File: src/ui/login.py
with open('src/ui/login.py', 'w') as f:
    f.write('''from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt6.QtCore import pyqtSignal
from auth import login

class LoginWindow(QWidget):
    login_success = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("ESCOM Login")
        self.setFixedSize(350, 250)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Title
        title = QLabel("⚡ ESCOM Fault System")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #0066cc;")
        title.setAlignment(0x0004)  # Align center
        layout.addWidget(title)
        
        layout.addWidget(QLabel("Login to continue"))
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        layout.addWidget(self.username_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.password_input)
        
        self.login_btn = QPushButton("Login")
        self.login_btn.setFixedHeight(40)
        self.login_btn.clicked.connect(self.handle_login)
        layout.addWidget(self.login_btn)
        
        # Demo credentials hint
        hint = QLabel("Demo: admin/admin123, tech1/tech123, user1/user123")
        hint.setStyleSheet("color: #6b7280; font-size: 11px;")
        hint.setWordWrap(True)
        hint.setAlignment(0x0004)
        layout.addWidget(hint)
        
        self.setLayout(layout)

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "Error", "Please enter both username and password.")
            return
        
        try:
            user = login(username, password)
            if user:
                self.login_success.emit(user)
            else:
                QMessageBox.warning(self, "Login Failed", "Invalid credentials. Please try again.")
        except Exception as e:
            QMessageBox.critical(self, "System Error", f"Could not connect to database: {str(e)}")
''')

# File: src/ui/customer.py
with open('src/ui/customer.py', 'w') as f:
    f.write('''from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTextEdit, QComboBox, 
                             QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView, QGroupBox)
from PyQt6.QtCore import Qt
from database import get_connection
from auth import Session

class CustomerDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.session = Session()
        self.init_ui()
        self.load_my_reports()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # Header
        header = QLabel(f"Welcome, {self.session.user['username']}!")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #1f2937;")
        layout.addWidget(header)
        
        # Report Form
        form_group = QGroupBox("Report a New Fault")
        form_layout = QVBoxLayout()
        
        # Fault type
        type_layout = QHBoxLayout()
        type_layout.addWidget(QLabel("Fault Type:"))
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Power Outage", "Fallen Pole", "Broken Wire", "Damaged Transformer", "Other"])
        self.type_combo.setMinimumWidth(200)
        type_layout.addWidget(self.type_combo)
        type_layout.addStretch()
        form_layout.addLayout(type_layout)
        
        # Address
        form_layout.addWidget(QLabel("Location Address:"))
        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText("Enter the location where the fault occurred")
        form_layout.addWidget(self.address_input)
        
        # Description
        form_layout.addWidget(QLabel("Description:"))
        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText("Describe the issue in detail...")
        self.desc_input.setMaximumHeight(80)
        form_layout.addWidget(self.desc_input)
        
        # Submit button
        self.submit_btn = QPushButton("📤 Submit Report")
        self.submit_btn.setFixedHeight(40)
        self.submit_btn.clicked.connect(self.submit_report)
        form_layout.addWidget(self.submit_btn)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Reports Table
        reports_group = QGroupBox("My Reported Faults")
        reports_layout = QVBoxLayout()
        
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["ID", "Type", "Status", "Date"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        reports_layout.addWidget(self.table)
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.load_my_reports)
        refresh_btn.setFixedWidth(100)
        reports_layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)
        
        reports_group.setLayout(reports_layout)
        layout.addWidget(reports_group)
        
        self.setLayout(layout)

    def submit_report(self):
        fault_type = self.type_combo.currentText()
        address = self.address_input.text().strip()
        desc = self.desc_input.toPlainText().strip()
        
        if not address:
            QMessageBox.warning(self, "Error", "Please provide a location address.")
            self.address_input.setFocus()
            return
            
        if not desc:
            QMessageBox.warning(self, "Error", "Please provide a description of the issue.")
            self.desc_input.setFocus()
            return
            
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO faults (reporter_id, fault_type, address, description) VALUES (?, ?, ?, ?)",
            (self.session.user['id'], fault_type, address, desc)
        )
        conn.commit()
        conn.close()
        
        QMessageBox.information(self, "Success", "✅ Fault reported successfully!\\nYou will be notified when it's assigned.")
        self.address_input.clear()
        self.desc_input.clear()
        self.load_my_reports()

    def load_my_reports(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, fault_type, status, created_at FROM faults WHERE reporter_id = ? ORDER BY created_at DESC", 
            (self.session.user['id'],)
        )
        reports = cursor.fetchall()
        conn.close()
        
        self.table.setRowCount(0)
        for row_data in reports:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for col, data in enumerate(row_data):
                item = QTableWidgetItem(str(data))
                # Color status
                if col == 2:  # Status column
                    status = str(data)
                    if status == "Resolved":
                        item.setBackground(Qt.GlobalColor.green)
                        item.setForeground(Qt.GlobalColor.white)
                    elif status in ["Pending", "Assigned"]:
                        item.setBackground(Qt.GlobalColor.yellow)
                    elif status == "In-Progress":
                        item.setBackground(Qt.GlobalColor.blue)
                        item.setForeground(Qt.GlobalColor.white)
                self.table.setItem(row, col, item)
''')

# File: src/ui/technician.py
with open('src/ui/technician.py', 'w') as f:
    f.write('''from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                             QTableWidget, QTableWidgetItem, QMessageBox, 
                             QHeaderView, QTextEdit, QComboBox, QGroupBox)
from PyQt6.QtCore import Qt
from database import get_connection
from auth import Session

class TechnicianDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.session = Session()
        self.init_ui()
        self.load_assignments()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # Header
        header = QLabel(f"👨‍🔧 Technician - {self.session.user['username']}")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #1f2937;")
        layout.addWidget(header)
        
        # Tasks Table
        tasks_group = QGroupBox("My Assigned Tasks")
        tasks_layout = QVBoxLayout()
        
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Fault Type", "Location", "Status", "Date"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
        tasks_layout.addWidget(self.table)
        
        tasks_group.setLayout(tasks_layout)
        layout.addWidget(tasks_group)
        
        # Update Action Area
        action_group = QGroupBox("Update Task")
        action_layout = QVBoxLayout()
        
        status_layout = QHBoxLayout()
        status_layout.addWidget(QLabel("Update Status:"))
        self.status_combo = QComboBox()
        self.status_combo.addItems(["Assigned", "In-Progress", "Resolved"])
        self.status_combo.setMinimumWidth(150)
        status_layout.addWidget(self.status_combo)
        status_layout.addStretch()
        action_layout.addLayout(status_layout)
        
        action_layout.addWidget(QLabel("Technician Notes:"))
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Add notes about your work...")
        self.notes_input.setMaximumHeight(60)
        action_layout.addWidget(self.notes_input)
        
        button_layout = QHBoxLayout()
        self.update_btn = QPushButton("✅ Update Task")
        self.update_btn.clicked.connect(self.update_task)
        self.update_btn.setEnabled(False)
        self.update_btn.setFixedHeight(40)
        button_layout.addWidget(self.update_btn)
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.load_assignments)
        refresh_btn.setFixedHeight(40)
        button_layout.addWidget(refresh_btn)
        
        action_layout.addLayout(button_layout)
        action_group.setLayout(action_layout)
        layout.addWidget(action_group)
        
        self.setLayout(layout)

    def load_assignments(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT f.id, f.fault_type, f.address, f.status, f.created_at 
            FROM faults f
            JOIN assignments a ON f.id = a.fault_id
            WHERE a.technician_id = ? AND f.status != 'Resolved'
            ORDER BY f.created_at DESC
        ''', (self.session.user['id'],))
        tasks = cursor.fetchall()
        conn.close()
        
        self.table.setRowCount(0)
        for row_data in tasks:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for col, data in enumerate(row_data):
                item = QTableWidgetItem(str(data))
                if col == 3:  # Status column
                    status = str(data)
                    if status == "Resolved":
                        item.setBackground(Qt.GlobalColor.green)
                        item.setForeground(Qt.GlobalColor.white)
                    elif status == "In-Progress":
                        item.setBackground(Qt.GlobalColor.blue)
                        item.setForeground(Qt.GlobalColor.white)
                    elif status == "Assigned":
                        item.setBackground(Qt.GlobalColor.yellow)
                self.table.setItem(row, col, item)
        
        self.update_btn.setEnabled(False)

    def on_selection_changed(self):
        self.update_btn.setEnabled(len(self.table.selectedItems()) > 0)
        if self.table.currentRow() >= 0:
            status = self.table.item(self.table.currentRow(), 3).text()
            index = self.status_combo.findText(status)
            if index >= 0:
                self.status_combo.setCurrentIndex(index)

    def update_task(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            return
        
        fault_id = int(self.table.item(selected_row, 0).text())
        new_status = self.status_combo.currentText()
        notes = self.notes_input.toPlainText().strip()
        
        if new_status == "Resolved" and not notes:
            reply = QMessageBox.question(
                self, "Confirm", 
                "Task will be marked as Resolved without notes. Continue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return
        
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE faults SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", 
            (new_status, fault_id)
        )
        
        if new_status == "Resolved":
            cursor.execute(
                "UPDATE assignments SET completed_at = CURRENT_TIMESTAMP, technician_notes = ? WHERE fault_id = ?",
                (notes, fault_id)
            )
        else:
            cursor.execute(
                "UPDATE assignments SET technician_notes = ? WHERE fault_id = ?",
                (notes, fault_id)
            )
            
        conn.commit()
        conn.close()
        
        QMessageBox.information(self, "Success", f"✅ Task #{fault_id} updated to '{new_status}'!")
        self.notes_input.clear()
        self.load_assignments()
''')

# File: src/ui/admin.py
with open('src/ui/admin.py', 'w') as f:
    f.write('''from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                             QTableWidget, QTableWidgetItem, QMessageBox, 
                             QHeaderView, QComboBox, QGroupBox)
from PyQt6.QtCore import Qt
from database import get_connection
from auth import Session

class AdminDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.session = Session()
        self.init_ui()
        self.load_data()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # Header
        header = QLabel("🔧 Admin Dashboard")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #1f2937;")
        layout.addWidget(header)
        
        # Stats
        self.stats_label = QLabel("Loading statistics...")
        self.stats_label.setStyleSheet("font-size: 14px; color: #4b5563;")
        layout.addWidget(self.stats_label)
        
        # Faults Table
        faults_group = QGroupBox("All Faults")
        faults_layout = QVBoxLayout()
        
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Type", "Location", "Status", "Date"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        faults_layout.addWidget(self.table)
        
        faults_group.setLayout(faults_layout)
        layout.addWidget(faults_group)
        
        # Assignment Area
        assign_group = QGroupBox("Assign Technician")
        assign_layout = QHBoxLayout()
        
        assign_layout.addWidget(QLabel("Assign selected fault to:"))
        self.tech_combo = QComboBox()
        self.tech_combo.setMinimumWidth(150)
        assign_layout.addWidget(self.tech_combo)
        
        self.assign_btn = QPushButton("📤 Assign")
        self.assign_btn.clicked.connect(self.assign_fault)
        self.assign_btn.setFixedHeight(35)
        assign_layout.addWidget(self.assign_btn)
        
        assign_layout.addStretch()
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.load_data)
        refresh_btn.setFixedHeight(35)
        assign_layout.addWidget(refresh_btn)
        
        assign_group.setLayout(assign_layout)
        layout.addWidget(assign_group)
        
        self.setLayout(layout)

    def load_data(self):
        conn = get_connection()
        cursor = conn.cursor()
        
        # Load Stats
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN status='Pending' THEN 1 ELSE 0 END) as pending,
                SUM(CASE WHEN status='Resolved' THEN 1 ELSE 0 END) as resolved,
                SUM(CASE WHEN status='Assigned' THEN 1 ELSE 0 END) as assigned,
                SUM(CASE WHEN status='In-Progress' THEN 1 ELSE 0 END) as in_progress
            FROM faults
        """)
        stats = cursor.fetchone()
        total = stats['total'] or 0
        pending = stats['pending'] or 0
        resolved = stats['resolved'] or 0
        assigned = stats['assigned'] or 0
        in_progress = stats['in_progress'] or 0
        
        self.stats_label.setText(
            f"📊 Total: {total} | ⏳ Pending: {pending} | 📌 Assigned: {assigned} | "
            f"🔧 In-Progress: {in_progress} | ✅ Resolved: {resolved}"
        )
        
        # Load Faults
        cursor.execute("""
            SELECT id, fault_type, address, status, created_at 
            FROM faults 
            ORDER BY 
                CASE status 
                    WHEN 'Pending' THEN 1 
                    WHEN 'Assigned' THEN 2 
                    WHEN 'In-Progress' THEN 3 
                    WHEN 'Resolved' THEN 4 
                END,
                created_at DESC
        """)
        faults = cursor.fetchall()
        
        self.table.setRowCount(0)
        for row_data in faults:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for col, data in enumerate(row_data):
                item = QTableWidgetItem(str(data))
                if col == 3:  # Status column
                    status = str(data)
                    if status == "Resolved":
                        item.setBackground(Qt.GlobalColor.green)
                        item.setForeground(Qt.GlobalColor.white)
                    elif status == "In-Progress":
                        item.setBackground(Qt.GlobalColor.blue)
                        item.setForeground(Qt.GlobalColor.white)
                    elif status == "Assigned":
                        item.setBackground(Qt.GlobalColor.yellow)
                    elif status == "Pending":
                        item.setBackground(Qt.GlobalColor.red)
                        item.setForeground(Qt.GlobalColor.white)
                self.table.setItem(row, col, item)
                
        # Load Technicians
        cursor.execute("""
            SELECT u.id, u.username 
            FROM users u
            JOIN technician_availability ta ON u.id = ta.technician_id
            WHERE u.role = 'Technician' AND ta.is_available = 1
        """)
        techs = cursor.fetchall()
        self.tech_combo.clear()
        if techs:
            for tid, tname in techs:
                self.tech_combo.addItem(tname, tid)
        else:
            self.tech_combo.addItem("No available technicians", -1)
            
        conn.close()

    def assign_fault(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Error", "Please select a fault from the table.")
            return
            
        fault_id = int(self.table.item(selected_row, 0).text())
        current_status = self.table.item(selected_row, 3).text()
        
        if current_status != "Pending":
            QMessageBox.warning(self, "Error", f"This fault is already {current_status}.")
            return
            
        tech_id = self.tech_combo.currentData()
        if tech_id == -1 or tech_id is None:
            QMessageBox.warning(self, "Error", "No technicians available for assignment.")
            return
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if already assigned
        cursor.execute("SELECT id FROM assignments WHERE fault_id = ?", (fault_id,))
        if cursor.fetchone():
            QMessageBox.warning(self, "Error", "This fault is already assigned.")
            conn.close()
            return
            
        cursor.execute(
            "INSERT INTO assignments (fault_id, technician_id) VALUES (?, ?)",
            (fault_id, tech_id)
        )
        cursor.execute(
            "UPDATE faults SET status = 'Assigned', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (fault_id,)
        )
        # Update technician availability
        cursor.execute(
            "UPDATE technician_availability SET current_load = current_load + 1 WHERE technician_id = ?",
            (tech_id,)
        )
        conn.commit()
        conn.close()
        
        QMessageBox.information(self, "Success", f"✅ Fault #{fault_id} assigned successfully!")
        self.load_data()
''')

print("✅ All files created successfully!")
print("\nNow run:")
print("  pip install -r requirements.txt")
print("  python run.py")