from PyQt6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QHBoxLayout, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from shs_registration.models import database, utils


class LoginWindow(QWidget):
    def __init__(self, app_main=None):
        super().__init__()
        self.app_main = app_main
        self.setWindowTitle("PROGRAHMED - Login")
        self.resize(1000, 520)
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(40, 40, 40, 40)

        # ---------------------------------------------
        # LEFT PANEL
        # ---------------------------------------------
        left = QVBoxLayout()

        logo = QLabel()
        logo.setObjectName('logo')
        try:
            # use the actual file present in repo
            pix = QPixmap('logo/logo.png.png')
            if not pix.isNull():
                # scale smoothly and keep aspect ratio; constrain max size
                scaled = pix.scaled(320, 120, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                logo.setPixmap(scaled)
                logo.setMaximumSize(scaled.size())
                logo.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        except Exception:
            logo.setText('PROGRAHMED')
            logo.setStyleSheet("font-size: 38px; font-weight: 600; color: #000000;")

        welcome = QLabel(
            "Hello and welcome! PROGRAHMED is here\n"
            "to guide you through your Senior High\n"
            "School journey."
        )
        welcome.setStyleSheet("font-size: 18px; font-weight: 600; color: #000000;")

        left.addWidget(logo)
        left.addSpacing(20)
        left.addWidget(welcome)
        left.addStretch()

        # ---------------------------------------------
        # RIGHT PANEL (LOGIN BOX)
        # ---------------------------------------------
        right = QVBoxLayout()

        box = QFrame()
        box.setStyleSheet("""
            QFrame {
                background: #E3E3E3;
                border-radius: 25px;
            }
            QLineEdit {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 20px;
                padding: 10px 15px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
            QPushButton {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 18px;
                padding: 7px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
            QPushButton:hover {
                background: #d0d0d0;
            }
        """)

        box_layout = QVBoxLayout(box)
        box_layout.setContentsMargins(40, 40, 40, 40)
        box_layout.setSpacing(18)

        self.username = QLineEdit()
        self.username.setPlaceholderText("Username")

        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)

        btn_login = QPushButton("LOG IN")
        btn_create = QPushButton("CREATE NEW ACCOUNT")

        btn_login.clicked.connect(self.login_clicked)
        btn_create.clicked.connect(self.create_account_clicked)

        forgot = QLabel("Forgot Password?")
        forgot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        forgot.setStyleSheet("font-size: 13px; font-weight: 600; color: #000000;")

        box_layout.addWidget(self.username)
        box_layout.addWidget(self.password)
        box_layout.addSpacing(10)
        box_layout.addWidget(btn_login)
        box_layout.addWidget(btn_create)
        box_layout.addSpacing(10)
        box_layout.addWidget(forgot)

        right.addWidget(box)
        right.addStretch()

        main_layout.addLayout(left, 2)
        main_layout.addLayout(right, 3)

        self.setLayout(main_layout)

    # ------------------------------
    # BUTTON ACTIONS
    # ------------------------------
    def login_clicked(self):
        username = self.username.text().strip()
        password = self.password.text()

        if not username or not password:
            utils.show_message(self, "Error", "Please enter both username and password.", QMessageBox.Icon.Warning)
            return

        user = database.login(username, password)
        if not user:
            utils.show_message(self, "Error", "Invalid username or password.", QMessageBox.Icon.Warning)
            return

        # Route based on role
        role = user.get('role', '').lower()
        try:
            if role == 'student':
                # Student login - pass user dict to dashboard
                if self.app_main:
                    self.app_main.show_student_dashboard(user)
                else:
                    utils.show_message(self, "Error", "App context not available.", QMessageBox.Icon.Warning)
            elif role == 'registrar':
                if self.app_main:
                    self.app_main.show_registrar_dashboard(user)
                else:
                    utils.show_message(self, "Error", "App context not available.", QMessageBox.Icon.Warning)
            elif role == 'admin':
                if self.app_main:
                    # Protect against import-time failures in admin dashboard
                    try:
                        self.app_main.show_admin_dashboard(user)
                    except Exception:
                        # fallback admin widget so login still succeeds
                        w = QWidget()
                        wl = QVBoxLayout(w)
                        wl.addWidget(QLabel('Admin Dashboard (fallback)'))
                        wl.addWidget(QLabel(f"Logged in as: {user.get('username','admin')}"))
                        self.app_main.main_window.add_page('admin_dashboard', w)
                        self.app_main.main_window.show_page('admin_dashboard')
                else:
                    utils.show_message(self, "Error", "App context not available.", QMessageBox.Icon.Warning)
            else:
                utils.show_message(self, "Error", "Unknown user role.", QMessageBox.Icon.Warning)
        except Exception as e:
            import traceback
            print(traceback.format_exc())
            utils.show_message(self, "Error", f"Failed to open dashboard: {e}", QMessageBox.Icon.Critical)

    def create_account_clicked(self):
        if self.app_main:
            self.app_main.show_account_type_selection()
