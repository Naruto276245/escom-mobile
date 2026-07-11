import sys
import os
from kivy.app import MDApp
from kivy.uix.screenmanager import ScreenManager
from kivymd.theming import ThemeManager
from database import init_db, DB_PATH

# Add the mobile directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.login import LoginScreen
from ui.customer import CustomerScreen
from ui.technician import TechnicianScreen
from ui.admin import AdminScreen

class ESCOMMobileApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.accent_palette = "Amber"
        
    def build(self):
        # Initialize database
        print(f"Initializing database at: {DB_PATH}")
        init_db()
        
        # Create screen manager
        self.sm = ScreenManager()
        
        # Add screens
        self.login_screen = LoginScreen(name='login')
        self.customer_screen = CustomerScreen(name='customer')
        self.technician_screen = TechnicianScreen(name='technician')
        self.admin_screen = AdminScreen(name='admin')
        
        self.sm.add_widget(self.login_screen)
        self.sm.add_widget(self.customer_screen)
        self.sm.add_widget(self.technician_screen)
        self.sm.add_widget(self.admin_screen)
        
        return self.sm
    
    def show_dashboard(self, user):
        role = user.get('role')
        if role == 'Customer':
            self.sm.current = 'customer'
        elif role == 'Technician':
            self.sm.current = 'technician'
        elif role == 'Admin':
            self.sm.current = 'admin'
        else:
            print(f"Unknown role: {role}")
    
    def show_login(self):
        self.sm.current = 'login'

if __name__ == "__main__":
    ESCOMMobileApp().run()
