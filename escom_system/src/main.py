import sys
import traceback
from PyQt6.QtWidgets import (QApplication, QMainWindow, QStackedWidget, QWidget, 
                             QVBoxLayout, QPushButton, QMessageBox, QHBoxLayout, QLabel)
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
                    color: white;
                    border: none;
                    border-radius: 4px;
                    font-weight: bold;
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
