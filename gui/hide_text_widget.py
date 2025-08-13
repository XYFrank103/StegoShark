from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QTextEdit, QLineEdit
)
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import Qt
from utils.validators import all_fields_filled, passwords_match
from utils.image_checker import is_supported_image
from stego.lsb_text import hide_text_in_image
from gui.common_dialogs import show_info, show_warning, show_error

class HideTextWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel("Hide Text in Image")
        title.setStyleSheet("font-weight: bold; font-size: 16px; margin-bottom: 10px;")
        layout.addWidget(title)

        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText("Enter secret text here...")

        self.cover_path = QLineEdit()
        self.cover_path.setPlaceholderText("Cover image file (PNG, BMP, TIFF, JPG, JPEG, GIF)")
        btn_browse_cover = QPushButton("...")

        cover_layout = QHBoxLayout()
        cover_layout.addWidget(self.cover_path)
        cover_layout.addWidget(btn_browse_cover)

        self.output_path = QLineEdit()
        self.output_path.setPlaceholderText("Output stego image path")
        btn_browse_output = QPushButton("...")

        output_layout = QHBoxLayout()
        output_layout.addWidget(self.output_path)
        output_layout.addWidget(btn_browse_output)

        password_label = QLabel("Password")
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setFixedWidth(200)

        self.pwd_action = QAction(QIcon("icons/view.png"), "Toggle", self.password)
        self.password.addAction(self.pwd_action, QLineEdit.ActionPosition.TrailingPosition)
        self.pwd_action.triggered.connect(self.toggle_password_visibility)

        password_layout = QHBoxLayout()
        password_layout.addWidget(password_label)
        password_layout.addStretch()
        password_layout.addWidget(self.password)

        confirm_label = QLabel("Confirm Password")
        self.confirm_password = QLineEdit()
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password.setFixedWidth(200)

        self.confirm_action = QAction(QIcon("icons/view.png"), "Toggle", self.confirm_password)
        self.confirm_password.addAction(self.confirm_action, QLineEdit.ActionPosition.TrailingPosition)
        self.confirm_action.triggered.connect(self.toggle_confirm_visibility)

        confirm_layout = QHBoxLayout()
        confirm_layout.addWidget(confirm_label)
        confirm_layout.addStretch()
        confirm_layout.addWidget(self.confirm_password)

        btn_hide = QPushButton("Hide")
        btn_hide.setFixedWidth(100)
        hide_btn_layout = QHBoxLayout()
        hide_btn_layout.addStretch()
        hide_btn_layout.addWidget(btn_hide)

        layout.addWidget(QLabel("Input Text"))
        layout.addWidget(self.text_input)
        layout.addWidget(QLabel("Cover File (Select Image File ONLY)"))
        layout.addLayout(cover_layout)
        layout.addWidget(QLabel("Output Stego File"))
        layout.addLayout(output_layout)
        layout.addLayout(password_layout)
        layout.addLayout(confirm_layout)
        layout.addLayout(hide_btn_layout)

        self.setLayout(layout)

        btn_browse_cover.clicked.connect(self.select_cover_image)
        btn_browse_output.clicked.connect(self.select_output_path)
        btn_hide.clicked.connect(self.perform_hide)

    def select_cover_image(self):
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "", "Images (*.png *.bmp *.tiff *.jpg *.jpeg *.gif)"
        )
        if file_name:
            self.cover_path.setText(file_name)

    def select_output_path(self):
        file_name, _ = QFileDialog.getSaveFileName(
            self, "Save Image", "", "PNG Image (*.png)"
        )
        if file_name:
            self.output_path.setText(file_name)

    def perform_hide(self):
        text = self.text_input.toPlainText()
        cover = self.cover_path.text()
        output = self.output_path.text()
        pwd = self.password.text()
        pwd2 = self.confirm_password.text()

        if not all_fields_filled(text, cover, output, pwd, pwd2):
            show_warning("Missing Input", "All fields must be filled.")
            return

        if not passwords_match(pwd, pwd2):
            show_warning("Password Mismatch", "The two passwords do not match.")
            return

        if not is_supported_image(cover):
            show_warning("Invalid Image", "Cover file must be PNG, BMP, TIFF, JPG, JPEG, or GIF.")
            return

        try:
            hide_text_in_image(cover, output, text, pwd, key_bits=128)
            show_info("Success", f"Text hidden successfully!\nSaved to:\n{output}")
        except Exception as e:
            show_error("Error", f"An error occurred during hiding:\n{str(e)}")

    def toggle_password_visibility(self):
        if self.password.echoMode() == QLineEdit.EchoMode.Password:
            self.password.setEchoMode(QLineEdit.EchoMode.Normal)
            self.pwd_action.setIcon(QIcon("icons/hide.png"))
        else:
            self.password.setEchoMode(QLineEdit.EchoMode.Password)
            self.pwd_action.setIcon(QIcon("icons/view.png"))

    def toggle_confirm_visibility(self):
        if self.confirm_password.echoMode() == QLineEdit.EchoMode.Password:
            self.confirm_password.setEchoMode(QLineEdit.EchoMode.Normal)
            self.confirm_action.setIcon(QIcon("icons/hide.png"))
        else:
            self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
            self.confirm_action.setIcon(QIcon("icons/view.png"))

    def reset_fields(self):
        self.text_input.clear()
        self.cover_path.clear()
        self.output_path.clear()
        self.password.clear()
        self.confirm_password.clear()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.pwd_action.setIcon(QIcon("icons/view.png"))
        self.confirm_action.setIcon(QIcon("icons/view.png"))
