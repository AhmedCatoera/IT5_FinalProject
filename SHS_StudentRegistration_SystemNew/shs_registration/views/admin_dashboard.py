from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QHeaderView, QTabWidget, QMessageBox,
    QTextEdit, QFileDialog, QSizePolicy
)
from PyQt6.QtCore import Qt
from shs_registration.models.database import (
    get_pending_registrars, approve_registrar, reject_registrar,
    get_total_student_registration_report, get_registration_status_report,
    get_students_per_grade_level, get_students_per_track_strand,
    get_document_submission_report, get_registrar_activity_report
)
from shs_registration.models.utils import show_message

# Optional pandas support for CSV export
try:
    import pandas as pd
    HAVE_PANDAS = True
except Exception:
    pd = None
    HAVE_PANDAS = False

import csv


class AdminDashboard(QWidget):
    """Minimal Admin Dashboard without matplotlib dependency."""

    def __init__(self, app_main=None, user=None):
        super().__init__()
        self.app_main = app_main
        self.user = user
        # Resize per user's request
        self.setWindowTitle("Admin Dashboard")
        self.resize(1200, 700)

        self.current_report_headers = []
        self.current_report_rows = []
        self.current_report_df = pd.DataFrame() if HAVE_PANDAS else None

        self._build_ui()
        try:
            self.load_pending_registrars()
            self.show_report('total')
        except Exception:
            pass

    def _build_ui(self):
        layout = QVBoxLayout()
        header = QHBoxLayout()
        title = QLabel("ADMIN DASHBOARD")
        title.setStyleSheet("font-size:20px; font-weight:700;")
        header.addWidget(title)
        header.addStretch()
        if self.user:
            header.addWidget(QLabel(f"Logged in as: {self.user.get('username','admin')}"))
        btn_logout = QPushButton('LOG OUT')
        btn_logout.clicked.connect(self.logout_clicked)
        header.addWidget(btn_logout)
        layout.addLayout(header)

        tabs = QTabWidget()

        # Registrars Tab
        reg_widget = QWidget()
        reg_layout = QVBoxLayout(reg_widget)
        self.registrar_table = QTableWidget()
        self.registrar_table.setColumnCount(6)
        self.registrar_table.setHorizontalHeaderLabels(['RegistrarID','FirstName','LastName','Email','Username','Actions'])
        self.registrar_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.registrar_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        reg_layout.addWidget(self.registrar_table)
        btn_refresh = QPushButton('REFRESH')
        btn_refresh.clicked.connect(self.load_pending_registrars)
        reg_layout.addWidget(btn_refresh, alignment=Qt.AlignmentFlag.AlignRight)
        tabs.addTab(reg_widget, 'Registrar Approvals')

        # Reports Tab
        reports_widget = QWidget()
        reports_layout = QVBoxLayout(reports_widget)
        btn_layout = QHBoxLayout()
        for key, label in (('total','Total Registrations'),('status','Status Report'),('grade','Grade Level'),('track','Track & Strand'),('docs','Document Submission'),('registrar','Registrar Activity')):
            b = QPushButton(label)
            b.clicked.connect(lambda _, t=key: self.show_report(t))
            btn_layout.addWidget(b)
        btn_layout.addStretch()
        reports_layout.addLayout(btn_layout)

        self.report_table = QTableWidget()
        self.report_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        reports_layout.addWidget(self.report_table)

        self.summary = QTextEdit()
        self.summary.setReadOnly(True)
        self.summary.setFixedHeight(140)
        reports_layout.addWidget(self.summary)

        export_btn = QPushButton('EXPORT CSV')
        export_btn.clicked.connect(self.export_current_report)
        reports_layout.addWidget(export_btn, alignment=Qt.AlignmentFlag.AlignRight)

        tabs.addTab(reports_widget, 'Reports')

        layout.addWidget(tabs)
        self.setLayout(layout)

    # Registrars
    def load_pending_registrars(self):
        try:
            regs = get_pending_registrars() or []
            self.registrar_table.setRowCount(len(regs))
            for i, r in enumerate(regs):
                self.registrar_table.setItem(i, 0, QTableWidgetItem(str(r.get('RegistrarID') or r.get('AccountID') or '')))
                self.registrar_table.setItem(i, 1, QTableWidgetItem(r.get('FirstName','')))
                self.registrar_table.setItem(i, 2, QTableWidgetItem(r.get('LastName','')))
                self.registrar_table.setItem(i, 3, QTableWidgetItem(r.get('Email','')))
                self.registrar_table.setItem(i, 4, QTableWidgetItem(r.get('Username','')))

                # Actions: add Approve (green) and Reject (red) buttons aligned right
                w = QWidget()
                actions = QHBoxLayout(w)
                actions.setContentsMargins(0, 0, 0, 0)
                actions.setSpacing(8)
                actions.addStretch()

                btn_a = QPushButton('Approve')
                btn_r = QPushButton('Reject')
                # style: green for accept, red for reject (matching review window intent)
                btn_a.setStyleSheet("""
                    QPushButton { background: #90EE90; color: #000000; padding: 6px 12px; font-weight: 600; border-radius: 8px; border: 2px solid #7CB342; }
                    QPushButton:hover { background: #7CCD7C; }
                """)
                btn_r.setStyleSheet("""
                    QPushButton { background: #FF6B6B; color: #ffffff; padding: 6px 12px; font-weight: 600; border-radius: 8px; border: 2px solid #FF5252; }
                    QPushButton:hover { background: #FF5252; }
                """)
                # modest fixed size
                btn_a.setFixedHeight(30)
                btn_r.setFixedHeight(30)

                rid = r.get('RegistrarID') or r.get('AccountID')
                btn_a.clicked.connect(lambda _, x=rid: self._approve(x))
                btn_r.clicked.connect(lambda _, x=rid: self._reject(x))

                actions.addWidget(btn_a)
                actions.addWidget(btn_r)
                self.registrar_table.setCellWidget(i, 5, w)

                # ensure row height accommodates buttons
                rh = max(36, btn_a.sizeHint().height() + 8)
                self.registrar_table.setRowHeight(i, rh)
        except Exception as e:
            show_message(self, 'Error', f'Failed to load registrars: {e}', QMessageBox.Icon.Critical)

    def _approve(self, rid):
        ok, msg = approve_registrar(rid)
        if ok:
            show_message(self, 'Success', msg, QMessageBox.Icon.Information)
            self.load_pending_registrars()
        else:
            show_message(self, 'Error', msg, QMessageBox.Icon.Critical)

    def _reject(self, rid):
        ok, msg = reject_registrar(rid)
        if ok:
            show_message(self, 'Success', msg, QMessageBox.Icon.Information)
            self.load_pending_registrars()
        else:
            show_message(self, 'Error', msg, QMessageBox.Icon.Critical)

    # Reports helpers
    def _set_report(self, headers, rows):
        self.report_table.clear()
        self.report_table.setColumnCount(len(headers))
        self.report_table.setHorizontalHeaderLabels(headers)
        self.report_table.setRowCount(len(rows))
        for r_i, row in enumerate(rows):
            for c_i, v in enumerate(row):
                it = QTableWidgetItem(str(v))
                it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.report_table.setItem(r_i, c_i, it)
        self.current_report_headers = headers
        self.current_report_rows = rows
        if HAVE_PANDAS:
            try:
                self.current_report_df = pd.DataFrame(rows, columns=headers)
            except Exception:
                self.current_report_df = None
        else:
            self.current_report_df = None

    def _rows_to_dicts(self):
        out = []
        for row in self.current_report_rows:
            out.append({self.current_report_headers[i]: row[i] if i < len(row) else None for i in range(len(self.current_report_headers))})
        return out

    def _update_summary(self):
        if not self.current_report_rows:
            self.summary.setPlainText('No data')
            return
        lines = [' | '.join([str(x) for x in r]) for r in self.current_report_rows[:12]]
        if len(self.current_report_rows) > 12:
            lines.append(f"...and {len(self.current_report_rows)-12} more rows")
        self.summary.setPlainText('\n'.join(lines))

    def show_report(self, t):
        try:
            if t == 'total':
                d = get_total_student_registration_report() or {}
                headers = ['Metric','Value']
                rows = [['Total Registrations', d.get('total_registrations',0)], ['Unique Students', d.get('unique_students',0)], ['Pending', d.get('pending_count',0)], ['Approved', d.get('approved_count',0)], ['Rejected', d.get('rejected_count',0)]]
                self._set_report(headers, rows)
            elif t == 'status':
                rows = get_registration_status_report() or []
                headers = ['Status','Count','Earliest','Latest']
                data = [[r.get('RegistrationStatus',''), r.get('count',0), r.get('earliest_date',''), r.get('latest_date','')] for r in rows]
                self._set_report(headers, data)
            elif t == 'grade':
                rows = get_students_per_grade_level() or []
                headers = ['Grade Level','Students','Registrations']
                data = [[r.get('grade_level',''), r.get('student_count',0), r.get('registration_count',0)] for r in rows]
                self._set_report(headers, data)
            elif t == 'track':
                rows = get_students_per_track_strand() or []
                headers = ['Track','Strand','Students','Registrations']
                data = [[r.get('track',''), r.get('strand',''), r.get('student_count',0), r.get('registration_count',0)] for r in rows]
                self._set_report(headers, data)
            elif t == 'docs':
                d = get_document_submission_report() or {}
                headers = ['Metric','Value']
                docs = d.get('documents_by_type', []) if isinstance(d, dict) else []
                data = [[x.get('DocumentType',''), x.get('count',0)] for x in docs]
                summary = [['Total Documents', d.get('total_documents',0)], ['Complete Registrations', d.get('complete_registrations',0)], ['Incomplete Registrations', d.get('incomplete_registrations',0)], ['Total Registrations', d.get('total_registrations',0)]]
                self._set_report(headers, summary + [['','']] + data)
            elif t == 'registrar':
                rows = get_registrar_activity_report() or []
                headers = ['First Name','Last Name','Email','Reviews','Approved','Rejected','First Review','Last Review']
                data = [[r.get('FirstName',''), r.get('LastName',''), r.get('Email',''), r.get('reviews_count',0), r.get('approved_count',0), r.get('rejected_count',0), r.get('first_review',''), r.get('last_review','')] for r in rows]
                self._set_report(headers, data)
            else:
                self._set_report(['Message'], [['Invalid report type']])

            self._update_summary()
        except Exception as e:
            show_message(self, 'Error', f'Failed to load report: {e}', QMessageBox.Icon.Critical)

    def export_current_report(self):
        try:
            if not self.current_report_rows:
                show_message(self, 'Info', 'No data to export', QMessageBox.Icon.Information)
                return
            path, _ = QFileDialog.getSaveFileName(self, 'Save CSV', 'report.csv', 'CSV Files (*.csv)')
            if not path:
                return
            if HAVE_PANDAS and self.current_report_df is not None:
                try:
                    self.current_report_df.to_csv(path, index=False)
                    show_message(self, 'Success', f'Exported to {path}', QMessageBox.Icon.Information)
                except Exception:
                    pass
            with open(path, 'w', newline='', encoding='utf-8') as f:
                w = csv.writer(f)
                w.writerow(self.current_report_headers)
                for row in self.current_report_rows:
                    w.writerow(row)
            show_message(self, 'Success', f'Exported to {path}', QMessageBox.Icon.Information)
        except Exception as e:
            show_message(self, 'Error', f'Export failed: {e}', QMessageBox.Icon.Critical)

    def logout_clicked(self):
        if self.app_main:
            try:
                self.app_main.show_login()
            except Exception:
                self.close()
