from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QLineEdit, QTextEdit
)
from PyQt6.QtCore import Qt
from gui.common_dialogs import show_info, show_warning, show_error
from crypto.rsa_sign import generate_rsa_keys, sign_file

class GenerateSignatureWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel("Generate Signature")
        title.setStyleSheet("font-weight: bold; font-size: 16px; margin-bottom: 10px;")
        layout.addWidget(title)

        self.input_file = QLineEdit()
        self.input_file.setPlaceholderText("Select file to sign")
        btn_browse_input = QPushButton("...")

        input_layout = QHBoxLayout()
        input_layout.addWidget(self.input_file)
        input_layout.addWidget(btn_browse_input)

        layout.addWidget(QLabel("Input File"))
        layout.addLayout(input_layout)

        self.output_sig = QLineEdit()
        self.output_sig.setPlaceholderText("Output signature file (.sig)")
        btn_browse_output = QPushButton("...")

        output_layout = QHBoxLayout()
        output_layout.addWidget(self.output_sig)
        output_layout.addWidget(btn_browse_output)

        layout.addWidget(QLabel("Output Signature File"))
        layout.addLayout(output_layout)

        self.public_key_text = QTextEdit()
        self.public_key_text.setPlaceholderText("Enter your public key here (or generate above)")

        btn_gen_keys = QPushButton("Generate Keys")
        btn_gen_keys.setFixedWidth(120)

        pubkey_layout = QHBoxLayout()
        pubkey_layout.addWidget(QLabel("Public Key"))
        pubkey_layout.addStretch()
        pubkey_layout.addWidget(btn_gen_keys)

        layout.addLayout(pubkey_layout)
        layout.addWidget(self.public_key_text)

        layout.addWidget(QLabel("Private Key"))
        self.private_key_text = QTextEdit()
        self.private_key_text.setPlaceholderText("Enter your private key here (or generate above)")
        layout.addWidget(self.private_key_text)

        btn_generate = QPushButton("Generate")
        btn_generate.setFixedWidth(100)
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_generate)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

        btn_browse_input.clicked.connect(self.select_input_file)
        btn_browse_output.clicked.connect(self.select_output_sig)
        btn_gen_keys.clicked.connect(self.generate_rsa_keypair)
        btn_generate.clicked.connect(self.perform_sign)

    def select_input_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Select File to Sign", "")
        if file_name:
            self.input_file.setText(file_name)

    def select_output_sig(self):
        file_name, _ = QFileDialog.getSaveFileName(
            self, "Save Signature File", "", "Signature Files (*.sig)"
        )
        if file_name:
            if not file_name.lower().endswith(".sig"):
                file_name += ".sig"
            self.output_sig.setText(file_name)

    def generate_rsa_keypair(self):
        pub_key, priv_key = generate_rsa_keys()
        self.public_key_text.setPlainText(pub_key)
        self.private_key_text.setPlainText(priv_key)

    def perform_sign(self):
        input_path = self.input_file.text()
        output_sig_path = self.output_sig.text()
        private_key_pem = self.private_key_text.toPlainText()

        if not input_path or not output_sig_path or not private_key_pem.strip():
            show_warning("Missing Input", "All fields must be filled.")
            return

        try:
            signature_b64 = sign_file(input_path, private_key_pem)
            with open(output_sig_path, "w") as f:
                f.write(signature_b64)

            show_info("Success", f"Signature generated and saved to:\n{output_sig_path}\n\n")
        except Exception as e:
            show_error("Error", f"An error occurred during signing:\n{str(e)}")

    def reset_fields(self):
        self.input_file.clear()
        self.output_sig.clear()
        self.public_key_text.clear()
        self.private_key_text.clear()
