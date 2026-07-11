import os
import re

files = [
    'src/main.py',
    'src/ui/login.py',
    'src/ui/customer.py',
    'src/ui/technician.py',
    'src/ui/admin.py'
]

for filepath in files:
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            content = f.read()
        
        # Replace PyQt6 with PyQt5
        content = content.replace('PyQt6', 'PyQt5')
        
        # Fix QtCore import
        content = content.replace('from PyQt5.QtCore import pyqtSignal', 'from PyQt5.QtCore import pyqtSignal')
        
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"✅ Updated {filepath}")
    else:
        print(f"❌ File not found: {filepath}")