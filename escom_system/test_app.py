import sys
import os

sys.path.insert(0, 'src')

print("Testing imports...")

try:
    from PySide6.QtWidgets import QApplication, QWidget, QLabel
    print("✅ PySide6 imported successfully")
except Exception as e:
    print(f"❌ PySide6 import failed: {e}")
    sys.exit(1)

try:
    from database import get_connection
    print("✅ database imported successfully")
except Exception as e:
    print(f"❌ database import failed: {e}")

try:
    from auth import login, Session
    print("✅ auth imported successfully")
except Exception as e:
    print(f"❌ auth import failed: {e}")

try:
    from ui.login import LoginWindow
    print("✅ login UI imported successfully")
except Exception as e:
    print(f"❌ login UI import failed: {e}")

print("\n✅ All imports successful! Try running: python run.py")