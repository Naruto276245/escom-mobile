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
from kivymd.uix.selectioncontrol import MDCheckbox
from database import get_connection
from auth import Session

KV = '''
<TechnicianScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        
        MDToolbar:
            title: "Technician Dashboard"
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
                    text: f"Technician: {root.username}"
                    font_style: "H5"
                    halign: "center"
                    theme_text_color: "Primary"
                    size_hint_y: None
                    height: "50dp"
                
                # Update Status Card
                MDCard:
                    size_hint_y: None
                    height: "250dp"
                    padding: "15dp"
                    radius: [10]
                    
                    MDBoxLayout:
                        orientation: 'vertical'
                        spacing: "15dp"
                        
                        MDLabel:
                            text: "Update Task Status"
                            font_style: "H6"
                            theme_text_color: "Primary"
                            size_hint_y: None
                            height: "30dp"
                        
                        MDTextField:
                            id: status
                            hint_text: "New Status"
                            mode: "rectangle"
                            size_hint_x: 1
                            height: "50dp"
                            required: True
                            readonly: True
                        
                        MDTextField:
                            id: notes
                            hint_text: "Notes"
                            mode: "rectangle"
                            size_hint_x: 1
                            height: "80dp"
                            multiline: True
                        
                        MDRaisedButton:
                            text: "Update Selected Task"
                            size_hint_x: 1
                            height: "50dp"
                            on_release: root.update_task()
                
                # Tasks Section
                MDLabel:
                    text: "Assigned Tasks"
                    font_style: "H6"
                    theme_text_color: "Primary"
                    size_hint_y: None
                    height: "30dp"
                
                MDCard:
                    size_hint_y: None
                    height: root.tasks_height
                    padding: "10dp"
                    radius: [10]
                    
                    MDBoxLayout:
                        id: tasks_container
                        orientation: 'vertical'
                        spacing: "10dp"
                        size_hint_y: None
                        height: self.minimum_height
                
                MDRaisedButton:
                    text: "Refresh Assignments"
                    size_hint_x: 1
                    height: "50dp"
                    on_release: root.load_assignments()
'''

class TechnicianScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.session = Session()
        self.username = self.session.user['username'] if self.session.user else "Guest"
        self.tasks_height = "100dp"
        self.selected_fault_id = None
        self.statuses = ["Assigned", "In-Progress", "Resolved"]
        
    def on_enter(self):
        self.username = self.session.user['username'] if self.session.user else "Guest"
        self.setup_status_menu()
        self.load_assignments()
    
    def setup_status_menu(self):
        menu_items = [
            {
                "viewclass": "OneLineListItem",
                "text": status,
                "on_release": lambda x=status: self.set_status(x),
            } for status in self.statuses
        ]
        self.status_menu = MDDropdownMenu(
            items=menu_items,
            width_mult=4,
        )
        self.status_menu.bind(
            caller=self.ids.status,
        )
        self.ids.status.bind(
            on_focus=lambda x, y: self.status_menu.open() if y else None
        )
    
    def set_status(self, status):
        self.ids.status.text = status
        self.status_menu.dismiss()
    
    def load_assignments(self):
        try:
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
            
            self.ids.tasks_container.clear_widgets()
            
            if not tasks:
                self.ids.tasks_container.add_widget(
                    MDLabel(
                        text="No assigned tasks",
                        halign="center",
                        theme_text_color="Secondary",
                        size_hint_y=None,
                        height="40dp"
                    )
                )
                self.tasks_height = "100dp"
                return
            
            for task in tasks:
                fault_id = task['id']
                fault_type = task['fault_type']
                address = task['address']
                status = task['status']
                date = task['created_at']
                
                status_color = self.get_status_color(status)
                
                task_card = MDCard(
                    size_hint_y=None,
                    height="100dp",
                    padding="10dp",
                    radius=[5]
                )
                
                task_layout = MDBoxLayout(
                    orientation='vertical',
                    spacing="5dp"
                )
                
                task_layout.add_widget(
                    MDLabel(
                        text=f"#{fault_id} - {fault_type}",
                        font_style="Subtitle1",
                        theme_text_color="Primary",
                        size_hint_y=None,
                        height="25dp"
                    )
                )
                
                task_layout.add_widget(
                    MDLabel(
                        text=f"Address: {address}",
                        font_style="Caption",
                        theme_text_color="Secondary",
                        size_hint_y=None,
                        height="20dp"
                    )
                )
                
                task_layout.add_widget(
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
                select_btn.bind(on_release=lambda x, fid=fault_id: self.select_task(fid))
                
                button_layout = MDBoxLayout(
                    orientation='horizontal',
                    size_hint_y=None,
                    height="40dp"
                )
                button_layout.add_widget(select_btn)
                button_layout.add_widget(MDLabel(size_hint_x=1))
                
                task_layout.add_widget(button_layout)
                task_card.add_widget(task_layout)
                self.ids.tasks_container.add_widget(task_card)
            
            self.tasks_height = f"{len(tasks) * 120}dp"
            
        except Exception as e:
            toast(f"Failed to load assignments: {str(e)}")
            print(f"Load assignments error: {e}")
    
    def select_task(self, fault_id):
        self.selected_fault_id = fault_id
        toast(f"Selected task #{fault_id}")
    
    def update_task(self):
        if self.selected_fault_id is None:
            toast("Please select a task first")
            return
        
        new_status = self.ids.status.text
        notes = self.ids.notes.text.strip()
        
        if new_status == "New Status":
            toast("Please select a status")
            return
        
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "UPDATE faults SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (new_status, self.selected_fault_id)
            )
            
            if new_status == "Resolved":
                cursor.execute(
                    "UPDATE assignments SET technician_notes = ?, completed_at = CURRENT_TIMESTAMP WHERE fault_id = ?",
                    (notes, self.selected_fault_id)
                )
            else:
                cursor.execute(
                    "UPDATE assignments SET technician_notes = ? WHERE fault_id = ?",
                    (notes, self.selected_fault_id)
                )
            
            conn.commit()
            conn.close()
            
            toast(f"Task #{self.selected_fault_id} updated successfully!")
            self.ids.notes.text = ""
            self.ids.status.text = "New Status"
            self.selected_fault_id = None
            self.load_assignments()
            
        except Exception as e:
            toast(f"Failed to update task: {str(e)}")
            print(f"Update task error: {e}")
    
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
