from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivymd.uix.toolbar import MDToolbar
from kivymd.toast import toast
from auth import login

KV = '''
<LoginScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        
        MDToolbar:
            title: "ESCOM Mobile"
            elevation: 4
            pos_hint: {"top": 1}
            specific_text_color: 1, 1, 1, 1
        
        MDBoxLayout:
            orientation: 'vertical'
            padding: "20dp"
            spacing: "20dp"
            size_hint_y: None
            height: self.minimum_height
            pos_hint: {"center_y": .5}
            
            MDLabel:
                text: "Login"
                font_style: "H4"
                halign: "center"
                theme_text_color: "Primary"
                size_hint_y: None
                height: "50dp"
            
            MDTextField:
                id: username
                hint_text: "Username"
                mode: "rectangle"
                size_hint_x: 1
                height: "50dp"
                required: True
            
            MDTextField:
                id: password
                hint_text: "Password"
                mode: "rectangle"
                password: True
                size_hint_x: 1
                height: "50dp"
                required: True
            
            MDRaisedButton:
                text: "Login"
                size_hint_x: 1
                height: "50dp"
                on_release: root.do_login()
            
            MDLabel:
                text: "Demo: admin/admin123, tech1/tech123, user1/user123"
                font_style: "Caption"
                halign: "center"
                theme_text_color: "Secondary"
                size_hint_y: None
                height: "30dp"
'''

class LoginScreen(Screen):
    def do_login(self):
        username = self.ids.username.text
        password = self.ids.password.text
        
        if not username or not password:
            toast("Please enter username and password")
            return
        
        user = login(username, password)
        if user:
            toast(f"Welcome {user['username']}!")
            app = MDApp.get_running_app()
            app.show_dashboard(user)
        else:
            toast("Invalid username or password")
    
    def on_enter(self):
        self.ids.username.text = ""
        self.ids.password.text = ""

Builder.load_string(KV)
