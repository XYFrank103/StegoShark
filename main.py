import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(sys.argv[0]))
sys.path.insert(0, os.path.join(BASE_DIR, "crypto"))
sys.path.insert(0, os.path.join(BASE_DIR, "stego"))
sys.path.insert(0, os.path.join(BASE_DIR, "utils"))
sys.path.insert(0, os.path.join(BASE_DIR, "gui"))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from gui.main_window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)

    app.setWindowIcon(QIcon(os.path.join("icons", "main.png")))

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
