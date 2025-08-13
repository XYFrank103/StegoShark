from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QMessageBox

def show_info(title, message):
    QMessageBox.information(None, title, message)

def show_warning(title, message):
    QMessageBox.warning(None, title, message)

def show_error(title, message):
    QMessageBox.critical(None, title, message)

def show_copyable_text(title, message):
    box = QMessageBox()
    box.setWindowTitle(title)
    box.setTextInteractionFlags(box.textInteractionFlags() | Qt.TextInteractionFlag.TextSelectableByMouse)
    box.setText(message)
    box.exec()
