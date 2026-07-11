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
from kivymd.toast import toast
from kivymd.uix.menu import MDDropdownMenu
from database import get_connection
from auth import Session

KV = '''
<AdminScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        
        MDToolbar:
            title: "Admin Dashboard"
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
                    text: "System Overview"
                    font_style: "H5"
                    halign: "center"
                    theme_text_color: "Primary"
                    size_hint_y: None
                    height: "50dp"
                
                # Stats Card
                MDCard:
                    size_hint_y: None
                    height: "100dp"
                    padding: "15dp"
                    radius: [10]
                    
                    MDBoxLayout:
                        orientation: 'vertical'
                        spacing: "10dp"
                        
                        MDLabel:
                            text: "System Statistics"
                            font_style: "H6"
                            theme_text_color: "Primary"
                            size_hint_y: None
                            height: "30dp"
                        
                        MDLabel:
                            id: stats_label
                            text: "Loading..."
                            font_style: "Body1"
                            theme_text_color: "Secondary"
                            size_hint_y: None
                            height: "30dp"
                
                # Assign Technician Card
                MDCard:
                    size_hint_y: None
                    height: "150dp"
                    padding: "15dp"
                    radius: [10]
                    
                    MDBoxLayout:
                        orientation: 'vertical'
                        spacing: "15dp"
                        
                        MDLabel:
                            text: "Assign Technician"
                            font_style: "H6"
                            theme_text_color: "Primary"
                            size_hint_y: None
                            height: "30dp"
                        
                        MDTextField:
                            id: technician
                            hint_text: "Select Technician"
                            mode: "rectangle"
                            size_hint_x: 1
                            height: "50dp"
                            required: True
                            readonly: True
                        
                        MDRaisedButton:
                            text: "Assign to Selected Fault"
                            size_hint_x: 1
                            height: "50dp"
                            on_release: root.assign_fault()
                
                # Faults Section
                MDLabel:
                    text: "All Fault Reports"
                    font_style: "H6"
                    theme_text_color: "Primary"
                    size_hint_y: None
                    height: "30dp"
                
                MDCard:
                    size_hint_y: None
                    height: root.faults_height
                    padding: "10dp"
                    radius: [10]
                    
                    MDBoxLayout:
                        id: faults_container
                        orientation: 'vertical'
                        spacing: "10dp"
                        size_hint_y: None
                        height: self.minimum_height
                
                MDRaisedButton:
                    text: "Refresh All Data"
                    size_hint_x: 1
                    height: "50dp"
                    on_release: root.load_data()
'''

class AdminScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.session = Session()
        self.faults_height = "100dp"
        self.selected_fault_id = None
        self.technicians = []
        
    def on_enter(self):
        self.setup_technician_menu()
        self.load_data()
    
    def setup_technician_menu(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, username FROM users WHERE role = 'Technician'")
            techs = cursor.fetchall()
            conn.close()
            
            self.technicians = [{"id": tech['id'], "username": tech['username']} for tech in techs]
            
            menu_items = [
                {
                    "viewclass": "OneLineListItem",
                    "text": tech['username'],
                    "on_release": lambda x=tech['username'], tid=tech['id']: self.set_technician(x, tid),
                } for tech in self.technicians
            ]
            
            self.tech_menu = MDDropdownMenu(
                items=menu_items,
                width_mult=4,
            )
            self.tech_menu.bind(
                caller=self.ids.technician,
            )
            self.ids.technician.bind(
                on_focus=lambda x, y: self.tech_menu.open() if y else None
            )
            
        except Exception as e:
            toast(f"Failed to load technicians: {str(e)}")
    
    def set_technician(self, username, tech_id):
        self.ids.technician.text = username
        self.selected_tech_id = tech_id
        self.tech_menu.dismiss()
    
    def load_data(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            # Load Stats
            cursor.execute("SELECT COUNT(*), SUM(CASE WHEN status='Pending' THEN 1 ELSE 0 END), SUM(CASE WHEN status='Resolved' THEN 1 ELSE 0 END) FROM faults")
            total, pending, resolved = cursor.fetchone()
            self.ids.stats_label.text = f"Total Faults: {total or 0} | Pending: {pending or 0} | Resolved: {resolved or 0}"
            
            # Load Faults
            cursor.execute("SELECT id, fault_type, address, status, created_at FROM faults ORDER BY created_at DESC")
            faults = cursor.fetchall()
            conn.close()
            
            self.ids.faults_container.clear_widgets()
            
            if not faults:
                self.ids.faults_container.add_widget(
                    MDLabel(
                        text="No fault reports",
                        halign="center",
                        theme_text_color="Secondary",
                        size_hint_y=None,
                        height="40dp"
                    )
                )
                self.faults_height = "100dp"
                return
            
            for fault in faults:
                fault_id = fault['id']
                fault_type = fault['fault_type']
                address = fault['address']
                status = fault['status']
                date = fault['created_at']
                
                status_color = self.get_status_color(status)
                
                fault_card = MDCard(
                    size_hint_y=None,
                    height="100dp",
                    padding="10dp",
                    radius=[5]
                )
                
                fault_layout = MDBoxLayout(
                    orientation='vertical',
                    spacing="5dp"
                )
                
                fault_layout.add_widget(
                    MDLabel(
                        text=f"#{fault_id} - {fault_type}",
                        font_style="Subtitle1",
                        theme_text_color="Primary",
                        size_hint_y=None,
                        height="25dp"
                    )
                )
                
                fault_layout.add_widget(
                    MDLabel(
                        text=f"Address: {address}",
                        font_style="Caption",
                        theme_text_color="Secondary",
                        size_hint_y=None,
                        height="20dp"
                    )
                )
                
                fault_layout.add_widget(
                    MDLabel(
                        text=f"Status: {status} | {date}",
                        font_style="Caption",
                        theme_text_color=status_color,
                        size_hint_y=None,
                        height="20dp"
                    )
                )
                
                select_btn = MDRaisedButton(
                    text="Select",
                    size_hint_x=None,
                    height="35dp",
                    width="100dp"
                )
                select_btn.bind(on_release=lambda x, fid=fault_id: self.select_fault(fid))
                
                button_layout = MDBoxLayout(
                    orientation='horizontal',
                    size_hint_y=None,
                    height="40dp"
                )
                button_layout.add_widget(select_btn)
                button_layout.add_widget(MDLabel(size_hint_x=1))
                
                fault_layout.add_widget(button_layout)
                fault_card.add_widget(fault_layout)
                self.ids.faults_container.add_widget(fault_card)
            
            self.faults_height = f"{len(faults) * 120}dp"
            
        except Exception as e:
            toast(f"Failed to load data: {str(e)}")
            print(f"Load data error: {e}")
    
    def select_fault(self, fault_id):
        self.selected_fault_id = fault_id
        toast(f"Selected fault #{fault_id}")
    
    def assign_fault(self):
        if self.selected_fault_id is None:
            toast("Please select a fault first")
            return
        
        if not hasattr(self, 'selected_tech_id'):
            toast("Please select a technician")
            return
        
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT id FROM assignments WHERE fault_id = ?", (self.selected_fault_id,))
            if cursor.fetchone():
                toast("This fault is already assigned")
                conn.close()
                return
            
            cursor.execute("INSERT INTO assignments (fault_id, technician_id) VALUES (?, ?)", 
                         (self.selected_fault_id, self.selected_tech_id))
            cursor.execute("UPDATE faults SET status = 'Assigned' WHERE id = ?", (self.selected_fault_id,))
            conn.commit()
            conn.close()
            
            toast(f"Fault #{self.selected_fault_id} assigned successfully!")
            self.ids.technician.text = "Select Technician"
            self.selected_fault_id = None
            self.selected_tech_id = None
            self.load_data()
            
        except Exception as e:
            toast(f"Failed to assign fault: {str(e)}")
            print(f"Assign fault error: {e}")
    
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
