import os
import re

def convert_file(filepath):
    if not os.path.exists(filepath):
        print(f"❌ File not found: {filepath}")
        return False
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace PyQt6 with PySide6
    content = content.replace('PyQt6', 'PySide6')
    
    # Replace pyqtSignal with Signal
    content = content.replace('from PySide6.QtCore import pyqtSignal', 'from PySide6.QtCore import Signal')
    content = content.replace('pyqtSignal', 'Signal')
    
    # Fix alignment flags
    content = content.replace('Qt.AlignmentFlag.AlignRight', 'Qt.AlignmentFlag.AlignRight')
    content = content.replace('Qt.AlignmentFlag', 'Qt.Alignment')
    
    # Write back
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ Converted: {filepath}")
    return True

# Files to convert
files = [
    'src/main.py',
    'src/ui/login.py',
    'src/ui/customer.py',
    'src/ui/technician.py',
    'src/ui/admin.py'
]

print("Converting PyQt6 to PySide6...")
for file in files:
    convert_file(file)

print("\n✅ All files converted to PySide6!")
print("Now run: python run.py")