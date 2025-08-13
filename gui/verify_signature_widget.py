from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QLineEdit, QTextEdit
)
from PyQt6.QtCore import Qt
from gui.common_dialogs import show_info, show_warning, show_error
from crypto.rsa_sign import verify_signature

class VerifySignatureWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel("Verify Signature")
        title.setStyleSheet("font-weight: bold; font-size: 16px; margin-bottom: 10px;")
        layout.addWidget(title)

        self.input_file = QLineEdit()
        self.input_file.setPlaceholderText("Select file to verify")
        btn_browse_input = QPushButton("...")

        input_layout = QHBoxLayout()
        input_layout.addWidget(self.input_file)
        input_layout.addWidget(btn_browse_input)

        layout.addWidget(QLabel("Input File"))
        layout.addLayout(input_layout)

        self.sig_file = QLineEdit()
        self.sig_file.setPlaceholderText("Select signature file (.sig)")
        btn_browse_sig = QPushButton("...")

        sig_layout = QHBoxLayout()
        sig_layout.addWidget(self.sig_file)
        sig_layout.addWidget(btn_browse_sig)

        layout.addWidget(QLabel("Signature File"))
        layout.addLayout(sig_layout)

        layout.addWidget(QLabel("Public Key"))
        self.public_key_text = QTextEdit()
        self.public_key_text.setPlaceholderText("Enter your public key here")
        layout.addWidget(self.public_key_text)

        btn_verify = QPushButton("Verify")
        btn_verify.setFixedWidth(100)
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_verify)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

        btn_browse_input.clicked.connect(self.select_input_file)
        btn_browse_sig.clicked.connect(self.select_signature_file)
        btn_verify.clicked.connect(self.perform_verify)

    def select_input_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Select File to Verify", "")
        if file_name:
            self.input_file.setText(file_name)

    def select_signature_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Select Signature File", "", "Signature Files (*.sig)")
        if file_name:
            self.sig_file.setText(file_name)

    def perform_verify(self):
        input_path = self.input_file.text()
        sig_path = self.sig_file.text()
        public_key_pem = self.public_key_text.toPlainText()

        if not input_path or not sig_path or not public_key_pem.strip():
            show_warning("Missing Input", "All fields must be filled.")
            return

        try:
            with open(sig_path, "r") as f:
                signature_b64 = f.read().strip()

            is_valid = verify_signature(input_path, signature_b64, public_key_pem)

            if is_valid:
                show_info("Signature Verified", "The file is authentic and has NOT been tampered with.")
            else:
                show_warning("Invalid Signature", "The file signature is NOT valid.")

        except Exception as e:
            show_error("Error", f"An error occurred during verification:\n{str(e)}")

    def reset_fields(self):
        self.input_file.clear()
        self.sig_file.clear()
        self.public_key_text.clear()
