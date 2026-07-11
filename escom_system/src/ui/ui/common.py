# ui/common.py
from PyQt6.QtWidgets import QMessageBox

def show_error(parent, title, message):
    """Show error message dialog"""
    QMessageBox.critical(parent, title, message)

def show_info(parent, title, message):
    """Show information message dialog"""
    QMessageBox.information(parent, title, message)

def show_warning(parent, title, message):
    """Show warning message dialog"""
    QMessageBox.warning(parent, title, message)

def confirm_action(parent, title, message):
    """Show confirmation dialog"""
    reply = QMessageBox.question(
        parent, title, message,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
    )
    return reply == QMessageBox.StandardButton.Yes