from PyQt6.QtWidgets import (    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout)
from PyQt6.QtCore import Qt


class AccountTypeSelectionWindow(QWidget):
    def __init__(self, app_main=None):
        super().__init__()
        self.app_main = app_main
        self.setWindowTitle("Create Account - Select Type")
        self.resize(600, 400)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(30)

        title = QLabel("SELECT ACCOUNT TYPE")
        title.setStyleSheet("font-size: 24px; font-weight: 600; color: #000000;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        layout.addStretch()

        # Buttons container
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(30)

        # Student Account Button
        btn_student = QPushButton("STUDENT\nACCOUNT")
        btn_student.setMinimumSize(200, 120)
        btn_student.setStyleSheet("""
            QPushButton {
                background: #E3E3E3;
                border: 3px solid #808080;
                border-radius: 20px;
                padding: 20px;
                font-size: 16px;
                font-weight: 600;
                color: #000000;
            }
            QPushButton:hover {
                background: #d0d0d0;
                border: 3px solid #6d6d6d;
            }
        """)
        btn_student.clicked.connect(self.student_clicked)
        buttons_layout.addWidget(btn_student)

        # Registrar Account Button
        btn_registrar = QPushButton("REGISTRAR\nACCOUNT")
        btn_registrar.setMinimumSize(200, 120)
        btn_registrar.setStyleSheet("""
            QPushButton {
                background: #E3E3E3;
                border: 3px solid #808080;
                border-radius: 20px;
                padding: 20px;
                font-size: 16px;
                font-weight: 600;
                color: #000000;
            }
            QPushButton:hover {
                background: #d0d0d0;
                border: 3px solid #6d6d6d;
            }
        """)
        btn_registrar.clicked.connect(self.registrar_clicked)
        buttons_layout.addWidget(btn_registrar)

        layout.addLayout(buttons_layout)
        layout.addStretch()

        # Back button
        btn_back = QPushButton("BACK")
        btn_back.setStyleSheet("""
            QPushButton {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 15px;
                padding: 8px 30px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
            QPushButton:hover {
                background: #d0d0d0;
            }
        """)
        btn_back.clicked.connect(self.back_clicked)
        layout.addWidget(btn_back, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(layout)

    def student_clicked(self):
        if self.app_main:
            self.app_main.show_student_registration()

    def registrar_clicked(self):
        if self.app_main:
            self.app_main.show_registrar_registration()

    def back_clicked(self):
        if self.app_main:
            self.app_main.show_login()

