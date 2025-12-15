from PyQt6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QFormLayout, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt
from shs_registration.models.database import create_registrar_account
from shs_registration.models.utils import show_message


class RegistrarRegistrationWindow(QWidget):
    def __init__(self, app_main=None):
        super().__init__()
        self.app_main = app_main
        self.setWindowTitle("Registrar Account Registration")
        self.resize(700, 600)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(20)

        title = QLabel("REGISTRAR ACCOUNT REGISTRATION")
        # mark header so global stylesheet formats it
        title.setObjectName('sectionHeader')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        info_label = QLabel(
            "Fill out the form below to request a registrar account.\n"
            "Your account will be pending approval by an administrator."
        )
        info_label.setStyleSheet("font-size: 12px; font-weight: 600; color: #000000;")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_label.setWordWrap(True)
        main_layout.addWidget(info_label)

        main_layout.addSpacing(20)

        # Form container
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background: #E3E3E3;
                border-radius: 15px;
            }
            QLineEdit {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 10px;
                padding: 8px 12px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
            QLineEdit:focus {
                border: 2px solid #6d6d6d;
            }
        """)

        form_layout = QFormLayout(form_frame)
        form_layout.setContentsMargins(30, 30, 30, 30)
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.first_name = QLineEdit()
        self.last_name = QLineEdit()
        self.email = QLineEdit()
        self.username = QLineEdit()
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_confirm = QLineEdit()
        self.password_confirm.setEchoMode(QLineEdit.EchoMode.Password)

        form_layout.addRow("FIRST NAME:", self.first_name)
        form_layout.addRow("LAST NAME:", self.last_name)
        form_layout.addRow("EMAIL:", self.email)
        form_layout.addRow("USERNAME:", self.username)
        form_layout.addRow("PASSWORD:", self.password)
        form_layout.addRow("CONFIRM PASSWORD:", self.password_confirm)

        main_layout.addWidget(form_frame)
        main_layout.addStretch()

        # Buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(15)

        btn_cancel = QPushButton("CANCEL")
        btn_cancel.setStyleSheet("""
            QPushButton {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 12px;
                padding: 10px 30px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
            QPushButton:hover {
                background: #d0d0d0;
            }
        """)
        btn_cancel.clicked.connect(self.cancel_clicked)

        btn_submit = QPushButton("SUBMIT REQUEST")
        btn_submit.setObjectName('primary')
        btn_submit.setStyleSheet("""
            QPushButton {
                background: #808080;
                color: #000000;
                border-radius: 12px;
                padding: 10px 30px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #6d6d6d;
            }
        """)
        btn_submit.clicked.connect(self.submit_clicked)

        buttons_layout.addWidget(btn_cancel)
        buttons_layout.addWidget(btn_submit)

        main_layout.addLayout(buttons_layout)

        self.setLayout(main_layout)

    def cancel_clicked(self):
        if self.app_main:
            self.app_main.show_login()

    def submit_clicked(self):
        try:
            # Validate inputs
            if not all([
                self.first_name.text().strip(),
                self.last_name.text().strip(),
                self.email.text().strip(),
                self.username.text().strip(),
                self.password.text().strip()
            ]):
                show_message(self, "Error", "Please fill in all required fields.", QMessageBox.Icon.Warning)
                return

            if self.password.text() != self.password_confirm.text():
                show_message(self, "Error", "Passwords do not match.", QMessageBox.Icon.Warning)
                return

            if len(self.password.text()) < 6:
                show_message(self, "Error", "Password must be at least 6 characters long.", QMessageBox.Icon.Warning)
                return

            # Create registrar account
            registrar_data = {
                'FirstName': self.first_name.text().strip(),
                'LastName': self.last_name.text().strip(),
                'Email': self.email.text().strip()
            }

            success, message = create_registrar_account(
                self.username.text().strip(),
                self.password.text(),
                registrar_data
            )

            if success:
                show_message(self, "Success",
                            "Registrar account request submitted successfully!\n"
                            "Please wait for administrator approval.",
                            QMessageBox.Icon.Information)
                # Navigate back to login after showing success message
                if self.app_main:
                    try:
                        self.app_main.show_login()
                    except Exception as e:
                        print(f"Error navigating to login: {e}")
                        # Try to show error message
                        show_message(self, "Warning",
                                    "Account created but there was an issue navigating to login.\n"
                                    "Please close and restart the application.",
                                    QMessageBox.Icon.Warning)
            else:
                show_message(self, "Error", f"Failed to create account: {message}", QMessageBox.Icon.Critical)
        except Exception as e:
            # Catch any unexpected errors to prevent program crash
            import traceback
            error_msg = f"An unexpected error occurred: {str(e)}\n\n{traceback.format_exc()}"
            print(error_msg)  # Print to console for debugging
            show_message(self, "Error",
                        f"An error occurred while creating your account.\n\n{str(e)}",
                        QMessageBox.Icon.Critical)
