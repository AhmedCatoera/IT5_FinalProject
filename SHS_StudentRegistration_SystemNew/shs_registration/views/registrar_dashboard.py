# Registrar dashboard view (based on user's provided code)
import os
import sys
if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.dirname(current_dir)
    if package_root not in sys.path:
        sys.path.insert(0, package_root)

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QHeaderView
)
from PyQt6.QtCore import Qt
from shs_registration.models.database import get_all_registrations
from shs_registration.models.utils import show_message
from shs_registration.views.registration_review import RegistrationReviewWindow


class RegistrarDashboard(QWidget):
    def __init__(self, app_main=None, user=None):
        super().__init__()
        self.app_main = app_main
        self.user = user
        self.setWindowTitle("Registrar Dashboard")
        self.resize(1400, 800)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # HEADER
        header = QHBoxLayout()
        header.setContentsMargins(30, 20, 30, 20)
        logo_bg = QLabel("PROGRAHMED")
        logo_bg.setStyleSheet("""
            QLabel { background: #808080; color: #000000; font-size:24px; font-weight:600; padding:10px 20px; border:2px solid #E3E3E3; border-radius:8px }
        """)
        header.addWidget(logo_bg)
        header.addStretch()

        # user area on the right: logged in + logout
        if self.user:
            user_label = QLabel(f"Logged in as: {self.user.get('username','admin')}")
            user_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #000000;")
            header.addWidget(user_label)

        btn_logout = QPushButton('LOG OUT')
        btn_logout.setObjectName('primary')
        btn_logout.clicked.connect(self.logout_clicked)
        header.addWidget(btn_logout)

        main_layout.addLayout(header)

        # TABLE
        table_container = QVBoxLayout()
        table_container.setContentsMargins(30, 20, 30, 20)
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            "REGISTRATION ID", "LRN", "FIRST NAME", "LAST NAME",
            "TRACK", "STRAND", "DATE SUBMITTED", "STATUS", "REMARKS", "REVIEW AT"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        # visual tuning
        self.table.setStyleSheet('''
            QTableWidget { background: #FFFFFF; gridline-color: #E3E3E3; }
            QHeaderView::section { background: #E3E3E3; border: 1px solid #808080; padding: 6px; border-radius: 6px; }
        ''')
        self.table.verticalHeader().setDefaultSectionSize(28)
        table_container.addWidget(self.table)
        main_layout.addLayout(table_container)

        # FOOTER - keep action buttons but remove the X close button
        footer = QHBoxLayout()
        footer.setContentsMargins(30, 10, 30, 30)
        footer.addStretch()
        self.btn_view = QPushButton('VIEW DOCUMENT')
        self.btn_view.clicked.connect(self.view_document_clicked)
        self.btn_view.setEnabled(False)
        self.btn_view.setObjectName('primary')
        footer.addWidget(self.btn_view)
        main_layout.addLayout(footer)

        self.setLayout(main_layout)

        # signals
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
        self.table.cellDoubleClicked.connect(self.on_row_double_clicked)

        self.load_registrations()

    def on_selection_changed(self):
        has_selection = len(self.table.selectedItems()) > 0
        self.btn_view.setEnabled(has_selection)

    def on_row_double_clicked(self, row, column):
        item = self.table.item(row, 0)
        if not item:
            show_message(self, 'Error', 'No registration selected')
            return
        reg_id = int(item.text())
        self.open_review_window(reg_id)

    def open_review_window(self, registration_id: int):
        win = RegistrationReviewWindow(self, registration_id, self.user)
        win.show()
        win.raise_()
        win.activateWindow()

    def load_registrations(self):
        try:
            regs = get_all_registrations()
            self.table.setRowCount(len(regs))
            for r_idx, reg in enumerate(regs):
                self.table.setItem(r_idx, 0, QTableWidgetItem(str(reg.get('registration_id', 'N/A'))))
                self.table.setItem(r_idx, 1, QTableWidgetItem(str(reg.get('student_number', 'N/A'))))
                self.table.setItem(r_idx, 2, QTableWidgetItem(str(reg.get('first_name', 'N/A'))))
                self.table.setItem(r_idx, 3, QTableWidgetItem(str(reg.get('last_name', 'N/A'))))
                self.table.setItem(r_idx, 4, QTableWidgetItem(str(reg.get('track', 'N/A'))))
                self.table.setItem(r_idx, 5, QTableWidgetItem(str(reg.get('strand', 'N/A'))))
                self.table.setItem(r_idx, 6, QTableWidgetItem(str(reg.get('submitted_at', 'N/A'))))
                self.table.setItem(r_idx, 7, QTableWidgetItem(str(reg.get('status', 'N/A'))))
                self.table.setItem(r_idx, 8, QTableWidgetItem(str(reg.get('notes', 'N/A'))))
                self.table.setItem(r_idx, 9, QTableWidgetItem(str(reg.get('processed_at', 'N/A'))))
        except Exception as e:
            show_message(self, 'Error', f'Failed to load registrations: {e}')

    def view_document_clicked(self):
        selected_rows = set()
        for it in self.table.selectedItems():
            selected_rows.add(it.row())
        if not selected_rows:
            show_message(self, 'Error', 'Please select a registration to view.')
            return
        row = list(selected_rows)[0]
        reg_id = int(self.table.item(row, 0).text())
        self.open_review_window(reg_id)

    def logout_clicked(self):
        if self.app_main:
            # use AppMain method to show login
            try:
                self.app_main.show_login()
            except Exception:
                # fallback: close widget
                self.close()
