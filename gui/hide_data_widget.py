from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QLineEdit, QComboBox
)
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import Qt
from utils.validators import all_fields_filled, passwords_match
from utils.image_checker import is_supported_image
from stego.lsb_file import hide_file_in_image
from gui.common_dialogs import show_info, show_warning, show_error
import os

class HideDataWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel("Hide Data in Image")
        title.setStyleSheet("font-weight: bold; font-size: 16px; margin-bottom: 10px;")
        layout.addWidget(title)

        self.file_path = QLineEdit()
        self.file_path.setPlaceholderText("Select file to hide")
        btn_browse_file = QPushButton("...")

        file_layout = QHBoxLayout()
        file_layout.addWidget(self.file_path)
        file_layout.addWidget(btn_browse_file)

        layout.addWidget(QLabel("Input Message File"))
        layout.addLayout(file_layout)

        self.cover_path = QLineEdit()
        self.cover_path.setPlaceholderText("Cover image file (PNG, BMP, TIFF, JPG, JPEG, GIF)")
        btn_browse_cover = QPushButton("...")

        cover_layout = QHBoxLayout()
        cover_layout.addWidget(self.cover_path)
        cover_layout.addWidget(btn_browse_cover)

        layout.addWidget(QLabel("Cover File (Select Image File ONLY)"))
        layout.addLayout(cover_layout)

        self.output_path = QLineEdit()
        self.output_path.setPlaceholderText("Output stego image")
        btn_browse_output = QPushButton("...")

        output_layout = QHBoxLayout()
        output_layout.addWidget(self.output_path)
        output_layout.addWidget(btn_browse_output)

        layout.addWidget(QLabel("Output Stego File"))
        layout.addLayout(output_layout)

        label_enc = QLabel("Encryption Algorithm")
        self.combo_enc = QComboBox()
        self.combo_enc.addItems(["AES-128", "AES-256"])

        enc_layout = QHBoxLayout()
        enc_layout.addWidget(label_enc)
        enc_layout.addStretch()
        enc_layout.addWidget(self.combo_enc)
        self.combo_enc.setFixedWidth(100)

        layout.addLayout(enc_layout)

        label_pwd = QLabel("Password")
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setFixedWidth(200)
        self.pwd_toggle = QAction(QIcon(os.path.join("icons", "view.png")), "", self.password)
        self.password.addAction(self.pwd_toggle, QLineEdit.ActionPosition.TrailingPosition)
        self.pwd_toggle.triggered.connect(self.toggle_password_visibility)

        pwd_layout = QHBoxLayout()
        pwd_layout.addWidget(label_pwd)
        pwd_layout.addStretch()
        pwd_layout.addWidget(self.password)

        label_confirm = QLabel("Confirm Password")
        self.confirm_password = QLineEdit()
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password.setFixedWidth(200)
        self.confirm_toggle = QAction(QIcon(os.path.join("icons", "view.png")), "", self.confirm_password)
        self.confirm_password.addAction(self.confirm_toggle, QLineEdit.ActionPosition.TrailingPosition)
        self.confirm_toggle.triggered.connect(self.toggle_confirm_visibility)

        confirm_layout = QHBoxLayout()
        confirm_layout.addWidget(label_confirm)
        confirm_layout.addStretch()
        confirm_layout.addWidget(self.confirm_password)

        layout.addLayout(pwd_layout)
        layout.addLayout(confirm_layout)

        btn_hide = QPushButton("Hide")
        btn_hide.setFixedWidth(100)
        hide_btn_layout = QHBoxLayout()
        hide_btn_layout.addStretch()
        hide_btn_layout.addWidget(btn_hide)
        layout.addLayout(hide_btn_layout)

        self.setLayout(layout)

        btn_browse_file.clicked.connect(self.select_secret_file)
        btn_browse_cover.clicked.connect(self.select_cover_image)
        btn_browse_output.clicked.connect(self.select_output_path)
        btn_hide.clicked.connect(self.perform_hide)

    def toggle_password_visibility(self):
        if self.password.echoMode() == QLineEdit.EchoMode.Password:
            self.password.setEchoMode(QLineEdit.EchoMode.Normal)
            self.pwd_toggle.setIcon(QIcon(os.path.join("icons", "hide.png")))
        else:
            self.password.setEchoMode(QLineEdit.EchoMode.Password)
            self.pwd_toggle.setIcon(QIcon(os.path.join("icons", "view.png")))

    def toggle_confirm_visibility(self):
        if self.confirm_password.echoMode() == QLineEdit.EchoMode.Password:
            self.confirm_password.setEchoMode(QLineEdit.EchoMode.Normal)
            self.confirm_toggle.setIcon(QIcon(os.path.join("icons", "hide.png")))
        else:
            self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
            self.confirm_toggle.setIcon(QIcon(os.path.join("icons", "view.png")))

    def select_secret_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Select File to Hide", "")
        if file_name:
            self.file_path.setText(file_name)

    def select_cover_image(self):
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Select Cover Image", "", "Images (*.png *.bmp *.tiff *.jpg *.jpeg *.gif)"
        )
        if file_name:
            self.cover_path.setText(file_name)

    def select_output_path(self):
        file_name, _ = QFileDialog.getSaveFileName(self, "Save Stego Image", "", "Image Files (*.png *.bmp *.tiff *.jpg *.jpeg *.gif)")
        if file_name:
            self.output_path.setText(file_name)

    def perform_hide(self):
        file_path = self.file_path.text()
        cover_path = self.cover_path.text()
        output_path = self.output_path.text()
        pwd = self.password.text()
        pwd2 = self.confirm_password.text()
        key_bits = 256 if self.combo_enc.currentText() == "AES-256" else 128

        if not all_fields_filled(file_path, cover_path, output_path, pwd, pwd2):
            show_warning("Missing Input", "All fields must be filled.")
            return

        if not passwords_match(pwd, pwd2):
            show_warning("Password Mismatch", "The two passwords do not match.")
            return

        if not is_supported_image(cover_path):
            show_warning("Invalid Cover Image", "The selected file is not a supported image.")
            return

        try:
            hide_file_in_image(file_path, cover_path, output_path, pwd, key_bits)
            show_info("Success", f"File hidden successfully!\nSaved to:\n{output_path}")
        except Exception as e:
            show_error("Error", f"An error occurred:\n{str(e)}")

    def reset_fields(self):
        self.file_path.clear()
        self.cover_path.clear()
        self.output_path.clear()
        self.password.clear()
        self.confirm_password.clear()
        self.combo_enc.setCurrentIndex(0)
