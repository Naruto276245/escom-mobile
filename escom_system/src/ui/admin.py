from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton, 
                             QTableWidget, QTableWidgetItem, QMessageBox, 
                             QHeaderView, QHBoxLayout, QComboBox, QGroupBox)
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
        layout.setSpacing(15)
        
        # Header
        header = QLabel(f"Admin Dashboard - System Overview")
        header.setStyleSheet("font-size: 20px; font-weight: bold; color: #0066cc;")
        layout.addWidget(header)
        
        # Stats Group
        stats_group = QGroupBox("System Statistics")
        stats_layout = QVBoxLayout()
        self.stats_label = QLabel("Total Faults: 0 | Pending: 0 | Resolved: 0")
        self.stats_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        stats_layout.addWidget(self.stats_label)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        # Faults Table Group
        faults_group = QGroupBox("All Fault Reports")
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
        assign_layout.addWidget(QLabel("Select Technician:"))
        self.tech_combo = QComboBox()
        assign_layout.addWidget(self.tech_combo)
        
        self.assign_btn = QPushButton("🔗 Assign Technician")
        self.assign_btn.clicked.connect(self.assign_fault)
        self.assign_btn.setFixedHeight(40)
        assign_layout.addWidget(self.assign_btn)
        assign_group.setLayout(assign_layout)
        layout.addWidget(assign_group)
        
        # Refresh button
        self.refresh_btn = QPushButton("🔄 Refresh All Data")
        self.refresh_btn.clicked.connect(self.load_data)
        self.refresh_btn.setFixedHeight(40)
        layout.addWidget(self.refresh_btn)
        
        self.setLayout(layout)

    def load_data(self):
        """Load all faults, stats, and technicians"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            # Load Stats
            cursor.execute("SELECT COUNT(*), SUM(CASE WHEN status='Pending' THEN 1 ELSE 0 END), SUM(CASE WHEN status='Resolved' THEN 1 ELSE 0 END) FROM faults")
            total, pending, resolved = cursor.fetchone()
            self.stats_label.setText(f"Total Faults: {total or 0} | Pending: {pending or 0} | Resolved: {resolved or 0}")
            
            # Load Faults
            cursor.execute("SELECT id, fault_type, address, status, created_at FROM faults ORDER BY created_at DESC")
            faults = cursor.fetchall()
            
            self.table.setRowCount(0)
            for row_data in faults:
                row = self.table.rowCount()
                self.table.insertRow(row)
                for col, data in enumerate(row_data):
                    item = QTableWidgetItem(str(data))
                    # Color status column
                    if col == 3:  # Status column
                        status = str(data)
                        if status == "Resolved":
                            item.setBackground(Qt.GlobalColor.green)
                            item.setForeground(Qt.GlobalColor.white)
                        elif status == "Pending":
                            item.setBackground(Qt.GlobalColor.red)
                            item.setForeground(Qt.GlobalColor.white)
                        elif status == "Assigned":
                            item.setBackground(Qt.GlobalColor.yellow)
                        elif status == "In-Progress":
                            item.setBackground(Qt.GlobalColor.blue)
                            item.setForeground(Qt.GlobalColor.white)
                    self.table.setItem(row, col, item)
                    
            # Load Technicians
            cursor.execute("SELECT id, username FROM users WHERE role = 'Technician'")
            techs = cursor.fetchall()
            self.tech_combo.clear()
            for tid, tname in techs:
                self.tech_combo.addItem(tname, tid)
                
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load data: {str(e)}")

    def assign_fault(self):
        """Assign selected fault to a technician"""
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Error", "Please select a fault from the table.")
            return
        
        if self.tech_combo.count() == 0:
            QMessageBox.warning(self, "Error", "No technicians available.")
            return
            
        try:
            fault_id = int(self.table.item(selected_row, 0).text())
            tech_id = self.tech_combo.currentData()
            
            conn = get_connection()
            cursor = conn.cursor()
            
            # Check if already assigned
            cursor.execute("SELECT id FROM assignments WHERE fault_id = ?", (fault_id,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Error", "This fault is already assigned.")
                conn.close()
                return
                
            cursor.execute("INSERT INTO assignments (fault_id, technician_id) VALUES (?, ?)", (fault_id, tech_id))
            cursor.execute("UPDATE faults SET status = 'Assigned' WHERE id = ?", (fault_id,))
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Success", f"✅ Fault #{fault_id} assigned successfully!")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to assign fault: {str(e)}")
