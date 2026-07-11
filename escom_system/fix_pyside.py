import os
import re

# Files to update
files_to_update = [
    'src/main.py',
    'src/ui/login.py',
    'src/ui/customer.py',
    'src/ui/technician.py',
    'src/ui/admin.py'
]

for filepath in files_to_update:
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            content = f.read()
        
        # Replace PyQt6 with PySide6
        content = content.replace('PyQt6', 'PySide6')
        content = content.replace('from PySide6.QtWidgets', 'from PySide6.QtWidgets')
        content = content.replace('Qt.AlignmentFlag', 'Qt.Alignment')
        
        # Fix specific imports
        content = content.replace('from PySide6.QtCore import pyqtSignal', 'from PySide6.QtCore import Signal')
        content = content.replace('pyqtSignal', 'Signal')
        
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"✅ Updated {filepath}")
    else:
        print(f"❌ File not found: {filepath}")

print("✅ All files updated to use PySide6")
