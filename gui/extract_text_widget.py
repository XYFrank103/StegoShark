from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QLineEdit, QDialog, QTextEdit, QDialogButtonBox
)
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import Qt
from utils.validators import all_fields_filled
from utils.image_checker import is_supported_image
from stego.lsb_text import extract_text_from_image
from gui.common_dialogs import show_warning, show_error
import os

class ExtractTextWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel("Extract Text from Image")
        title.setStyleSheet("font-weight: bold; font-size: 16px; margin-bottom: 10px;")
        layout.addWidget(title)

        self.stego_path = QLineEdit()
        self.stego_path.setPlaceholderText("Select stego image")
        btn_browse_stego = QPushButton("...")

        stego_layout = QHBoxLayout()
        stego_layout.addWidget(self.stego_path)
        stego_layout.addWidget(btn_browse_stego)

        layout.addWidget(QLabel("Input Stego File"))
        layout.addLayout(stego_layout)

        password_label = QLabel("Password")
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setPlaceholderText("")
        self.password.setFixedWidth(200)

        self.toggle_action = QAction(QIcon(os.path.join("icons", "view.png")), "", self.password)
        self.password.addAction(self.toggle_action, QLineEdit.ActionPosition.TrailingPosition)
        self.toggle_action.triggered.connect(self.toggle_password_visibility)

        password_layout = QHBoxLayout()
        password_layout.addWidget(password_label)
        password_layout.addStretch()
        password_layout.addWidget(self.password)

        layout.addLayout(password_layout)

        btn_extract = QPushButton("Extract")
        btn_extract.setFixedWidth(100)

        extract_btn_layout = QHBoxLayout()
        extract_btn_layout.addStretch()
        extract_btn_layout.addWidget(btn_extract)

        layout.addLayout(extract_btn_layout)

        self.setLayout(layout)

        btn_browse_stego.clicked.connect(self.select_stego_image)
        btn_extract.clicked.connect(self.perform_extract)

    def toggle_password_visibility(self):
        if self.password.echoMode() == QLineEdit.EchoMode.Password:
            self.password.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_action.setIcon(QIcon(os.path.join("icons", "hide.png")))
        else:
            self.password.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_action.setIcon(QIcon(os.path.join("icons", "view.png")))

    def select_stego_image(self):
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "", "Images (*.png *.bmp *.tiff *.jpg *.jpeg *.gif)"
        )
        if file_name:
            self.stego_path.setText(file_name)

    def perform_extract(self):
        stego = self.stego_path.text()
        pwd = self.password.text()

        if not all_fields_filled(stego, pwd):
            show_warning("Missing Input", "All fields must be filled.")
            return

        if not is_supported_image(stego):
            show_warning("Invalid File", "The selected file is not a supported image.")
            return

        try:
            extracted_text = extract_text_from_image(stego, pwd, key_bits=128)
            self.show_extracted_dialog(extracted_text)
        except ValueError as ve:
            show_warning("Extraction Failed", str(ve))
        except Exception as e:
            show_error("Error", f"An error occurred during extraction:\n{str(e)}")

    def show_extracted_dialog(self, text: str):
        dialog = QDialog(self)
        dialog.setWindowTitle("Extracted Text")

        layout = QVBoxLayout()

        label = QLabel("Extracted Text:")
        layout.addWidget(label)

        text_box = QTextEdit()
        text_box.setText(text)
        text_box.setReadOnly(True)
        text_box.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(text_box)

        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        button_box.accepted.connect(dialog.accept)
        layout.addWidget(button_box)

        dialog.setLayout(layout)
        dialog.resize(500, 300)
        dialog.exec()

    def reset_fields(self):
        self.stego_path.clear()
        self.password.clear()
