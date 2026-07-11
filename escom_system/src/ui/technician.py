from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton, 
                             QTableWidget, QTableWidgetItem, QMessageBox, 
                             QHeaderView, QHBoxLayout, QTextEdit, QComboBox, QGroupBox)
from PyQt6.QtCore import Qt
from database import get_connection
from auth import Session
from datetime import datetime

class TechnicianDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.session = Session()
        self.init_ui()
        self.load_assignments()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Header
        header = QLabel(f"Technician Dashboard - {self.session.user['username']}")
        header.setStyleSheet("font-size: 20px; font-weight: bold; color: #0066cc;")
        layout.addWidget(header)
        
        # Assigned Tasks Table
        tasks_group = QGroupBox("Assigned Tasks")
        tasks_layout = QVBoxLayout()
        
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Fault ID", "Type", "Address", "Status", "Date"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
        tasks_layout.addWidget(self.table)
        
        tasks_group.setLayout(tasks_layout)
        layout.addWidget(tasks_group)
        
        # Action Group
        self.action_group = QGroupBox("Update Task Status")
        action_layout = QVBoxLayout()
        
        self.status_combo = QComboBox()
        self.status_combo.addItems(["Assigned", "In-Progress", "Resolved"])
        action_layout.addWidget(QLabel("Update Status:"))
        action_layout.addWidget(self.status_combo)
        
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Add completion notes...")
        self.notes_input.setMaximumHeight(80)
        action_layout.addWidget(QLabel("Notes:"))
        action_layout.addWidget(self.notes_input)
        
        self.update_btn = QPushButton("✅ Update Task")
        self.update_btn.clicked.connect(self.update_task)
        self.update_btn.setEnabled(False)
        self.update_btn.setFixedHeight(40)
        action_layout.addWidget(self.update_btn)
        
        self.action_group.setLayout(action_layout)
        layout.addWidget(self.action_group)
        
        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh Assignments")
        refresh_btn.clicked.connect(self.load_assignments)
        refresh_btn.setFixedHeight(40)
        layout.addWidget(refresh_btn)
        
        self.setLayout(layout)

    def load_assignments(self):
        """Load all assigned tasks for the technician"""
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
            
            self.table.setRowCount(0)
            for row_data in tasks:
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
                        elif status == "In-Progress":
                            item.setBackground(Qt.GlobalColor.blue)
                            item.setForeground(Qt.GlobalColor.white)
                        elif status == "Assigned":
                            item.setBackground(Qt.GlobalColor.yellow)
                    self.table.setItem(row, col, item)
            
            self.update_btn.setEnabled(False)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load assignments: {str(e)}")

    def on_selection_changed(self):
        """Enable update button when a row is selected"""
        self.update_btn.setEnabled(len(self.table.selectedItems()) > 0)

    def update_task(self):
        """Update the selected task status and notes"""
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Error", "Please select a task to update.")
            return
        
        try:
            fault_id = int(self.table.item(selected_row, 0).text())
            new_status = self.status_combo.currentText()
            notes = self.notes_input.toPlainText().strip()
            
            conn = get_connection()
            cursor = conn.cursor()
            
            # Update fault status
            cursor.execute(
                "UPDATE faults SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (new_status, fault_id)
            )
            
            # Update assignment notes and completion time
            if new_status == "Resolved":
                cursor.execute(
                    "UPDATE assignments SET technician_notes = ?, completed_at = CURRENT_TIMESTAMP WHERE fault_id = ?",
                    (notes, fault_id)
                )
            else:
                cursor.execute(
                    "UPDATE assignments SET technician_notes = ? WHERE fault_id = ?",
                    (notes, fault_id)
                )
            
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Success", f"✅ Task #{fault_id} updated successfully!")
            self.notes_input.clear()
            self.status_combo.setCurrentIndex(0)
            self.load_assignments()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update task: {str(e)}")
