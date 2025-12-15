import sys
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel

from shs_registration.controllers.main_controller import MainController
from shs_registration.views.login_window import LoginWindow
from shs_registration.views.main_window import MainWindow
from shs_registration.views.account_type_selection import AccountTypeSelectionWindow
from shs_registration.views.student_registration import StudentRegistrationWindow
from shs_registration.views.registrar_registration import RegistrarRegistrationWindow
from shs_registration.views.registrar_dashboard import RegistrarDashboard
from shs_registration.views.student_dashboard import StudentDashboard


class AppMain:
    """Application-level navigation using a single MainWindow with stacked pages."""
    def __init__(self):
        self.controller = MainController()
        # create single MainWindow and register pages
        self.main_window = MainWindow(controller=self.controller, app_main=self)
        # enforce fixed window size requested
        self.main_window.setFixedSize(1200, 700)

        # create pages (widgets) and add to main window stack
        self.pages = {}
        # instantiate pages now so they can receive app_main when needed
        self.pages['login'] = LoginWindow(app_main=self)
        self.pages['account_selection'] = AccountTypeSelectionWindow(app_main=self)
        self.pages['student_registration'] = StudentRegistrationWindow(app_main=self)
        self.pages['registrar_registration'] = RegistrarRegistrationWindow(app_main=self)
        # dashboards are created lazily when user logs in (so they can receive user dict)

        for name, widget in list(self.pages.items()):
            self.main_window.add_page(name, widget)

    def show_login(self):
        self.main_window.show()
        self.main_window.show_page('login')

    def show_account_type_selection(self):
        self.main_window.show()
        self.main_window.show_page('account_selection')

    def show_student_registration(self):
        self.main_window.show()
        self.main_window.show_page('student_registration')

    def show_registrar_registration(self):
        self.main_window.show()
        self.main_window.show_page('registrar_registration')

    def show_student_dashboard(self, user: dict):
        # create or replace student dashboard page with user
        page = StudentDashboard(app_main=self, user=user)
        self.main_window.add_page('student_dashboard', page)
        self.main_window.show_page('student_dashboard')

    def show_registrar_dashboard(self, user: dict):
        page = RegistrarDashboard(app_main=self, user=user)
        self.main_window.add_page('registrar_dashboard', page)
        self.main_window.show_page('registrar_dashboard')

    def show_admin_dashboard(self, user: dict):
        # Try to import the full AdminDashboard; if it fails (e.g., missing matplotlib),
        # fall back to a lightweight admin page so login still works.
        try:
            from shs_registration.views.admin_dashboard import AdminDashboard
            page = AdminDashboard(app_main=self, user=user)
        except Exception as e:
            # Fallback minimal admin widget
            w = QWidget()
            wl = QVBoxLayout(w)
            wl.addWidget(QLabel('Admin Dashboard (fallback)'))
            wl.addWidget(QLabel(f"Logged in as: {user.get('username','admin')}"))
            page = w
        self.main_window.add_page('admin_dashboard', page)
        self.main_window.show_page('admin_dashboard')


def main():
    app = QApplication(sys.argv)

    # Global application stylesheet: theme uses gray #808080 and white #E3E3E3
    # fonts and input widgets forced to semi-bold (600).
    app.setStyleSheet(r"""
    QLabel { font-weight: 600; color: #000000; font-size:13px; }

    QLineEdit, QComboBox, QDateEdit, QSpinBox, QPlainTextEdit, QTextEdit, QTableWidget {
        background: #E3E3E3;
        border: 1px solid #808080;
        border-radius: 8px;
        padding: 6px 10px;
        font-size: 13px;
        font-weight: 600; /* semi-bold for inputs */
        color: #111111;
        min-height: 22px;
    }

    QComboBox { padding-right: 28px; }
    QDateEdit { padding-right: 28px; }

    QComboBox::drop-down, QDateEdit::drop-down {
        subcontrol-origin: padding;
        subcontrol-position: center right;
        width: 24px;
        border: none;
        background: transparent;
        margin-right: 4px;
    }
    QComboBox::down-arrow, QDateEdit::down-arrow {
        width: 8px;
        height: 8px;
        image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='8' height='8' viewBox='0 0 12 12'><polygon points='2,4 10,4 6,9' fill='%23222' /></svg>");
        margin: 0 6px 0 0;
    }

    QLabel#sectionHeader { font-size: 22px; font-weight: 700; margin-bottom: 12px; }

    QPushButton {
        background: #E3E3E3;
        border: 2px solid #808080;
        border-radius: 12px;
        padding: 8px 14px;
        font-weight: 600;
        color: #000000;
    }
    QPushButton:hover { background: #d0d0d0; }

    QPushButton#primary {
        background: #808080;
        color: #ffffff;
        border: none;
    }
    QPushButton#primary:hover { background: #6d6d6d; }
    """)

    app_main = AppMain()
    app_main.show_login()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
