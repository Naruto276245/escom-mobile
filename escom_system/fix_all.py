import os
import re
import shutil

def update_file(filepath):
    if not os.path.exists(filepath):
        return False
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace all PyQt6 with PySide6
    content = content.replace('PyQt6', 'PySide6')
    
    # Fix signal imports
    content = content.replace('from PySide6.QtCore import pyqtSignal', 'from PySide6.QtCore import Signal')
    content = content.replace('pyqtSignal', 'Signal')
    
    # Fix alignment flags
    content = content.replace('Qt.AlignmentFlag', 'Qt.Alignment')
    
    # Fix QMessageBox.StandardButton
    content = content.replace('QMessageBox.StandardButton', 'QMessageBox.StandardButton')
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return True

print("🔄 Converting all files from PyQt6 to PySide6...")

# Update main files
files_to_update = [
    'src/main.py',
    'src/ui/login.py',
    'src/ui/customer.py',
    'src/ui/technician.py',
    'src/ui/admin.py'
]

for file in files_to_update:
    if update_file(file):
        print(f"✅ Updated: {file}")
    else:
        print(f"❌ Not found: {file}")

print("\n✅ All files converted!")
print("Running application...")

# Now run the application
os.system('python run.py')