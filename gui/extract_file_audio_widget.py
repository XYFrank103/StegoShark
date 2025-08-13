from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QLineEdit
)
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import Qt
from utils.validators import all_fields_filled
from stego.lsb_audio_file import extract_file_from_wav_encrypted
from gui.common_dialogs import show_info, show_warning, show_error
import os

class ExtractFileAudioWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel("Extract Data from Audio")
        title.setStyleSheet("font-weight: bold; font-size: 16px; margin-bottom: 10px;")
        layout.addWidget(title)

        self.stego_path = QLineEdit()
        self.stego_path.setPlaceholderText("Select stego audio")
        btn_browse_stego = QPushButton("...")

        stego_layout = QHBoxLayout()
        stego_layout.addWidget(self.stego_path)
        stego_layout.addWidget(btn_browse_stego)

        layout.addWidget(QLabel("Input Stego File"))
        layout.addLayout(stego_layout)

        self.output_path = QLineEdit()
        self.output_path.setPlaceholderText("Output file name (without extension)")
        btn_browse_output = QPushButton("...")

        output_layout = QHBoxLayout()
        output_layout.addWidget(self.output_path)
        output_layout.addWidget(btn_browse_output)

        layout.addWidget(QLabel("Output Data File"))
        layout.addLayout(output_layout)

        password_label = QLabel("Password")
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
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

        btn_browse_stego.clicked.connect(self.select_stego_audio)
        btn_browse_output.clicked.connect(self.select_output_path)
        btn_extract.clicked.connect(self.perform_extract)

    def toggle_password_visibility(self):
        if self.password.echoMode() == QLineEdit.EchoMode.Password:
            self.password.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_action.setIcon(QIcon(os.path.join("icons", "hide.png")))
        else:
            self.password.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_action.setIcon(QIcon(os.path.join("icons", "view.png")))

    def select_stego_audio(self):
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Select Stego Audio", "", "WAV Files (*.wav)"
        )
        if file_name:
            self.stego_path.setText(file_name)

    def select_output_path(self):
        file_name, _ = QFileDialog.getSaveFileName(
            self, "Save Extracted File", "", "All Files (*)"
        )
        if file_name:
            self.output_path.setText(file_name)

    def perform_extract(self):
        stego = self.stego_path.text()
        output = self.output_path.text()
        pwd = self.password.text()

        if not all_fields_filled(stego, output, pwd):
            show_warning("Missing Input", "All fields must be filled.")
            return

        if not stego.lower().endswith(".wav"):
            show_warning("Invalid File", "The selected file must be a WAV audio file.")
            return

        try:
            data, ext, key_bits = extract_file_from_wav_encrypted(stego, pwd)
            full_output = output + '.' + ext
            with open(full_output, 'wb') as f:
                f.write(data)
            algo_str = "AES-128" if key_bits == 128 else "AES-256"
            show_info("Success", f"File extracted using {algo_str} and saved as:\n{full_output}")
        except ValueError as ve:
            show_warning("Extraction Failed", str(ve))
        except Exception as e:
            show_error("Error", f"An error occurred during extraction:\n{str(e)}")

    def reset_fields(self):
        self.stego_path.clear()
        self.output_path.clear()
        self.password.clear()
