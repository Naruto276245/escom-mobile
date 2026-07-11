from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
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
        
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO faults (reporter_id, fault_type, address, description) VALUES (?, ?, ?, ?)",
                (self.session.user['id'], fault_type, address, desc)
            )
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Success", "Fault reported successfully!\nYou will be notified when it's assigned.")
            self.address_input.clear()
            self.desc_input.clear()
            self.load_my_reports()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to submit report: {str(e)}")
            print(f"Report submission error: {e}")

    def load_my_reports(self):
        try:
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
                        elif status == "Pending":
                            item.setBackground(Qt.GlobalColor.red)
                            item.setForeground(Qt.GlobalColor.white)
                        elif status == "Assigned":
                            item.setBackground(Qt.GlobalColor.yellow)
                        elif status == "In-Progress":
                            item.setBackground(Qt.GlobalColor.blue)
                            item.setForeground(Qt.GlobalColor.white)
                    self.table.setItem(row, col, item)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load reports: {str(e)}")
            print(f"Load reports error: {e}")