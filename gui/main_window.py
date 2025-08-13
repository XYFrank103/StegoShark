from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QStackedLayout, QLabel
)
from gui.hide_text_widget import HideTextWidget
from gui.extract_text_widget import ExtractTextWidget
from gui.hide_data_widget import HideDataWidget
from gui.extract_data_widget import ExtractDataWidget
from gui.hide_text_audio_widget import HideTextAudioWidget
from gui.extract_text_audio_widget import ExtractTextAudioWidget
from gui.hide_file_audio_widget import HideFileAudioWidget
from gui.extract_file_audio_widget import ExtractFileAudioWidget
from gui.generate_signature_widget import GenerateSignatureWidget
from gui.verify_signature_widget import VerifySignatureWidget

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("StegoShark")
        self.resize(900, 600)

        main_layout = QHBoxLayout(self)

        self.sidebar = QVBoxLayout()
        self.sidebar.setSpacing(8)

        self.sidebar.addWidget(QLabel("<b>Text Hiding in Image</b>"))
        self.btn_hide_text = QPushButton("Hide Text")
        self.btn_extract_text = QPushButton("Extract Text")
        self.sidebar.addWidget(self.btn_hide_text)
        self.sidebar.addWidget(self.btn_extract_text)

        self.sidebar.addSpacing(16)
        self.sidebar.addWidget(QLabel("<b>Data Hiding in Image</b>"))
        self.btn_hide_data = QPushButton("Hide Data")
        self.btn_extract_data = QPushButton("Extract Data")
        self.sidebar.addWidget(self.btn_hide_data)
        self.sidebar.addWidget(self.btn_extract_data)

        self.sidebar.addSpacing(16)
        self.sidebar.addWidget(QLabel("<b>Text Hiding in Audio</b>"))
        self.btn_hide_text_audio = QPushButton("Hide Text")
        self.btn_extract_text_audio = QPushButton("Extract Text")
        self.sidebar.addWidget(self.btn_hide_text_audio)
        self.sidebar.addWidget(self.btn_extract_text_audio)

        self.sidebar.addSpacing(16)
        self.sidebar.addWidget(QLabel("<b>Data Hiding in Audio</b>"))
        self.btn_hide_file_audio = QPushButton("Hide Data")
        self.btn_extract_file_audio = QPushButton("Extract Data")
        self.sidebar.addWidget(self.btn_hide_file_audio)
        self.sidebar.addWidget(self.btn_extract_file_audio)

        self.sidebar.addSpacing(16)
        self.sidebar.addWidget(QLabel("<b>Digital Signature</b>"))
        self.btn_generate_signature = QPushButton("Generate Signature")
        self.btn_verify_signature = QPushButton("Verify Signature")
        self.sidebar.addWidget(self.btn_generate_signature)
        self.sidebar.addWidget(self.btn_verify_signature)

        self.sidebar.addStretch()

        self.stack = QStackedLayout()
        self.page_hide_text = HideTextWidget()
        self.page_extract_text = ExtractTextWidget()
        self.page_hide_data = HideDataWidget()
        self.page_extract_data = ExtractDataWidget()
        self.page_hide_text_audio = HideTextAudioWidget()
        self.page_extract_text_audio = ExtractTextAudioWidget()
        self.page_hide_file_audio = HideFileAudioWidget()
        self.page_extract_file_audio = ExtractFileAudioWidget()
        self.page_generate_signature = GenerateSignatureWidget()
        self.page_verify_signature = VerifySignatureWidget()

        self.stack.addWidget(self.page_hide_text)
        self.stack.addWidget(self.page_extract_text)
        self.stack.addWidget(self.page_hide_data)
        self.stack.addWidget(self.page_extract_data)
        self.stack.addWidget(self.page_hide_text_audio)
        self.stack.addWidget(self.page_extract_text_audio)
        self.stack.addWidget(self.page_hide_file_audio)
        self.stack.addWidget(self.page_extract_file_audio)
        self.stack.addWidget(self.page_generate_signature)
        self.stack.addWidget(self.page_verify_signature)

        main_layout.addLayout(self.sidebar, stretch=1)
        main_layout.addLayout(self.stack, stretch=4)

        self.buttons = [
            self.btn_hide_text,
            self.btn_extract_text,
            self.btn_hide_data,
            self.btn_extract_data,
            self.btn_hide_text_audio,
            self.btn_extract_text_audio,
            self.btn_hide_file_audio,
            self.btn_extract_file_audio,
            self.btn_generate_signature,
            self.btn_verify_signature
        ]

        self.default_style = "QPushButton { padding: 6px; text-align: left; }"
        self.active_style = (
            "QPushButton { background-color: #1e1e1e; color: white; padding: 6px; text-align: left; }"
        )

        self.btn_hide_text.clicked.connect(lambda: self.switch_page(0))
        self.btn_extract_text.clicked.connect(lambda: self.switch_page(1))
        self.btn_hide_data.clicked.connect(lambda: self.switch_page(2))
        self.btn_extract_data.clicked.connect(lambda: self.switch_page(3))
        self.btn_hide_text_audio.clicked.connect(lambda: self.switch_page(4))
        self.btn_extract_text_audio.clicked.connect(lambda: self.switch_page(5))
        self.btn_hide_file_audio.clicked.connect(lambda: self.switch_page(6))
        self.btn_extract_file_audio.clicked.connect(lambda: self.switch_page(7))
        self.btn_generate_signature.clicked.connect(lambda: self.switch_page(8))
        self.btn_verify_signature.clicked.connect(lambda: self.switch_page(9))

        self.switch_page(0)

    def switch_page(self, index: int):
        for btn in self.buttons:
            btn.setStyleSheet(self.default_style)

        self.buttons[index].setStyleSheet(self.active_style)

        pages = [
            self.page_hide_text,
            self.page_extract_text,
            self.page_hide_data,
            self.page_extract_data,
            self.page_hide_text_audio,
            self.page_extract_text_audio,
            self.page_hide_file_audio,
            self.page_extract_file_audio,
            self.page_generate_signature,
            self.page_verify_signature
        ]
        if hasattr(pages[index], "reset_fields"):
            pages[index].reset_fields()

        self.stack.setCurrentIndex(index)
