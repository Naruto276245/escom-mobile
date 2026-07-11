from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivymd.uix.toolbar import MDToolbar
from kivymd.uix.card import MDCard
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.spinner import MDSpinner
from kivymd.toast import toast
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.list import TwoLineAvatarIconListItem, ILeftBodyTouch
from kivymd.uix.selectioncontrol import MDCheckbox
from database import get_connection
from auth import Session

KV = '''
<CustomerScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        
        MDToolbar:
            title: "Customer Dashboard"
            elevation: 4
            pos_hint: {"top": 1}
            specific_text_color: 1, 1, 1, 1
            right_action_items: [["logout", lambda x: root.do_logout()]]
        
        MDScrollView:
            MDBoxLayout:
                orientation: 'vertical'
                padding: "20dp"
                spacing: "20dp"
                size_hint_y: None
                height: self.minimum_height
                
                MDLabel:
                    text: f"Welcome, {root.username}!"
                    font_style: "H5"
                    halign: "center"
                    theme_text_color: "Primary"
                    size_hint_y: None
                    height: "50dp"
                
                # Report Form Card
                MDCard:
                    size_hint_y: None
                    height: "300dp"
                    padding: "15dp"
                    radius: [10]
                    
                    MDBoxLayout:
                        orientation: 'vertical'
                        spacing: "15dp"
                        
                        MDLabel:
                            text: "Report a New Fault"
                            font_style: "H6"
                            theme_text_color: "Primary"
                            size_hint_y: None
                            height: "30dp"
                        
                        MDTextField:
                            id: fault_type
                            hint_text: "Fault Type"
                            mode: "rectangle"
                            size_hint_x: 1
                            height: "50dp"
                            required: True
                            readonly: True
                        
                        MDTextField:
                            id: address
                            hint_text: "Location Address"
                            mode: "rectangle"
                            size_hint_x: 1
                            height: "50dp"
                            required: True
                        
                        MDTextField:
                            id: description
                            hint_text: "Description"
                            mode: "rectangle"
                            size_hint_x: 1
                            height: "80dp"
                            multiline: True
                            required: True
                        
                        MDRaisedButton:
                            text: "Submit Report"
                            size_hint_x: 1
                            height: "50dp"
                            on_release: root.submit_report()
                
                # Reports Section
                MDLabel:
                    text: "My Reported Faults"
                    font_style: "H6"
                    theme_text_color: "Primary"
                    size_hint_y: None
                    height: "30dp"
                
                MDCard:
                    size_hint_y: None
                    height: root.reports_height
                    padding: "10dp"
                    radius: [10]
                    
                    MDBoxLayout:
                        id: reports_container
                        orientation: 'vertical'
                        spacing: "10dp"
                        size_hint_y: None
                        height: self.minimum_height
                
                MDRaisedButton:
                    text: "Refresh"
                    size_hint_x: 1
                    height: "50dp"
                    on_release: root.load_reports()
'''

class CustomerScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.session = Session()
        self.username = self.session.user['username'] if self.session.user else "Guest"
        self.reports_height = "100dp"
        self.fault_types = ["Power Outage", "Fallen Pole", "Broken Wire", "Damaged Transformer", "Other"]
        
    def on_enter(self):
        self.username = self.session.user['username'] if self.session.user else "Guest"
        self.setup_fault_type_menu()
        self.load_reports()
    
    def setup_fault_type_menu(self):
        menu_items = [
            {
                "viewclass": "OneLineListItem",
                "text": fault_type,
                "on_release": lambda x=fault_type: self.set_fault_type(x),
            } for fault_type in self.fault_types
        ]
        self.fault_type_menu = MDDropdownMenu(
            items=menu_items,
            width_mult=4,
        )
        self.fault_type_menu.bind(
            caller=self.ids.fault_type,
        )
        self.ids.fault_type.bind(
            on_focus=lambda x, y: self.fault_type_menu.open() if y else None
        )
    
    def set_fault_type(self, fault_type):
        self.ids.fault_type.text = fault_type
        self.fault_type_menu.dismiss()
    
    def submit_report(self):
        fault_type = self.ids.fault_type.text
        address = self.ids.address.text.strip()
        description = self.ids.description.text.strip()
        
        if not fault_type or fault_type == "Fault Type":
            toast("Please select a fault type")
            return
        
        if not address:
            toast("Please provide a location address")
            return
        
        if not description:
            toast("Please provide a description of the issue")
            return
        
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO faults (reporter_id, fault_type, address, description) VALUES (?, ?, ?, ?)",
                (self.session.user['id'], fault_type, address, description)
            )
            conn.commit()
            conn.close()
            
            toast("Fault reported successfully!")
            self.ids.address.text = ""
            self.ids.description.text = ""
            self.ids.fault_type.text = "Fault Type"
            self.load_reports()
        except Exception as e:
            toast(f"Failed to submit report: {str(e)}")
            print(f"Report submission error: {e}")
    
    def load_reports(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, fault_type, status, created_at FROM faults WHERE reporter_id = ? ORDER BY created_at DESC", 
                (self.session.user['id'],)
            )
            reports = cursor.fetchall()
            conn.close()
            
            self.ids.reports_container.clear_widgets()
            
            if not reports:
                self.ids.reports_container.add_widget(
                    MDLabel(
                        text="No reports yet",
                        halign="center",
                        theme_text_color="Secondary",
                        size_hint_y=None,
                        height="40dp"
                    )
                )
                self.reports_height = "100dp"
                return
            
            for report in reports:
                report_id = report['id']
                fault_type = report['fault_type']
                status = report['status']
                date = report['created_at']
                
                status_color = self.get_status_color(status)
                
                report_card = MDCard(
                    size_hint_y=None,
                    height="80dp",
                    padding="10dp",
                    radius=[5]
                )
                
                report_layout = MDBoxLayout(
                    orientation='vertical',
                    spacing="5dp"
                )
                
                report_layout.add_widget(
                    MDLabel(
                        text=f"#{report_id} - {fault_type}",
                        font_style="Subtitle1",
                        theme_text_color="Primary",
                        size_hint_y=None,
                        height="25dp"
                    )
                )
                
                report_layout.add_widget(
                    MDLabel(
                        text=f"Status: {status} | {date}",
                        font_style="Caption",
                        theme_text_color=status_color,
                        size_hint_y=None,
                        height="20dp"
                    )
                )
                
                report_card.add_widget(report_layout)
                self.ids.reports_container.add_widget(report_card)
            
            self.reports_height = f"{len(reports) * 100}dp"
            
        except Exception as e:
            toast(f"Failed to load reports: {str(e)}")
            print(f"Load reports error: {e}")
    
    def get_status_color(self, status):
        if status == "Resolved":
            return "Custom"
        elif status == "Pending":
            return "Error"
        elif status == "Assigned":
            return "Hint"
        elif status == "In-Progress":
            return "Primary"
        return "Secondary"
    
    def do_logout(self):
        from auth import logout
        logout()
        app = MDApp.get_running_app()
        app.show_login()

Builder.load_string(KV)
