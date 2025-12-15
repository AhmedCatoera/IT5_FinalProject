"""
Student Dashboard View
Shows student profile and registration status
"""

from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,
    QScrollArea, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QPainter, QBrush, QColor, QPainterPath
from shs_registration.models import database, utils
import os


class StudentDashboard(QWidget):
    def __init__(self, app_main=None, user: dict = None):
        super().__init__()
        self.app_main = app_main
        self.user = user
        self.student = None
        self.registration = None

        self.setWindowTitle("Student Dashboard")
        self.resize(1200, 700)
        self.init_ui()
        self.load_data()

    def init_ui(self):
        """Initialize UI"""
        main = QHBoxLayout()
        main.setContentsMargins(30, 20, 30, 20)
        self.setLayout(main)

        # Left: Student Info (scrollable)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        info_widget = QWidget()
        info_layout = QVBoxLayout(info_widget)
        info_layout.setSpacing(20)

        # Header
        header = QLabel(f"WELCOME {self.user.get('username', '').upper()}!")
        header.setStyleSheet("font-size: 28px; font-weight: 700; color: #000000;")
        info_layout.addWidget(header)

        # Student Information Section
        info_layout.addWidget(self._create_section_label("STUDENT INFORMATION"))

        self.lrn_edit = QLineEdit()
        self.lrn_edit.setReadOnly(True)
        self.name_edit = QLineEdit()
        self.name_edit.setReadOnly(True)
        self.email_edit = QLineEdit()
        self.email_edit.setReadOnly(True)
        self.phone_edit = QLineEdit()
        self.phone_edit.setReadOnly(True)

        for label_text, edit in [
            ("LRN", self.lrn_edit),
            ("Full Name", self.name_edit),
            ("Email", self.email_edit),
            ("Phone", self.phone_edit),
        ]:
            row = self._create_form_row(label_text, edit)
            info_layout.addLayout(row)

        # Academic Information Section
        info_layout.addWidget(self._create_section_label("ACADEMIC INFORMATION"))

        self.grade_edit = QLineEdit()
        self.grade_edit.setReadOnly(True)
        self.track_edit = QLineEdit()
        self.track_edit.setReadOnly(True)
        self.strand_edit = QLineEdit()
        self.strand_edit.setReadOnly(True)

        for label_text, edit in [
            ("Grade Level", self.grade_edit),
            ("Track", self.track_edit),
            ("Strand", self.strand_edit),
        ]:
            row = self._create_form_row(label_text, edit)
            info_layout.addLayout(row)

        # Registration Status Section
        info_layout.addWidget(self._create_section_label("REGISTRATION STATUS"))

        self.status_label = QLabel("PENDING")
        self.status_label.setStyleSheet("""
            QLabel {
                background: #FFF3CD;
                color: #000000;
                padding: 10px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 16px;
            }
        """)
        info_layout.addWidget(self.status_label)

        # Documents Section
        info_layout.addWidget(self._create_section_label("DOCUMENTS"))
        self.docs_layout = QVBoxLayout()
        info_layout.addLayout(self.docs_layout)

        info_layout.addStretch()

        # Logout Button
        logout_btn = QPushButton("LOG OUT")
        logout_btn.setStyleSheet("""
            QPushButton {
                background: #808080;
                color: white;
                padding: 10px 20px;
                border-radius: 8px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #6d6d6d;
            }
        """)
        logout_btn.clicked.connect(self.logout_clicked)
        info_layout.addWidget(logout_btn)

        scroll.setWidget(info_widget)
        main.addWidget(scroll, 3)

        # Right: Photo
        photo_layout = QVBoxLayout()
        photo_label = QLabel("STUDENT PHOTO")
        photo_label.setStyleSheet("font-size: 18px; font-weight: 600;")
        photo_layout.addWidget(photo_label, alignment=Qt.AlignmentFlag.AlignCenter)

        self.photo_frame = PhotoFrame()
        self.photo_frame.setFixedSize(200, 200)
        photo_layout.addWidget(self.photo_frame, alignment=Qt.AlignmentFlag.AlignCenter)
        photo_layout.addStretch()

        main.addLayout(photo_layout, 1)

    def _create_section_label(self, text: str) -> QLabel:
        """Create a section header label"""
        lbl = QLabel(text)
        lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #000000; margin-top: 10px;")
        return lbl

    def _create_form_row(self, label_text: str, edit: QLineEdit) -> QHBoxLayout:
        """Create a form row with label and edit"""
        row = QHBoxLayout()
        lbl = QLabel(label_text)
        lbl.setFixedWidth(120)
        lbl.setStyleSheet("font-weight: 600;")
        edit.setStyleSheet("""
            QLineEdit {
                background: #F6F6F6;
                border: 1px solid #9a9a9a;
                border-radius: 6px;
                padding: 6px 8px;
                font-size: 13px;
            }
        """)
        row.addWidget(lbl)
        row.addWidget(edit)
        return row

    def load_data(self):
        """Load student data and registration status"""
        try:
            if not self.user or not self.user.get('id'):
                utils.show_message(self, "Error", "No user context", QMessageBox.Icon.Warning)
                return

            # Get student record
            self.student = database.get_student_by_account(self.user.get('id'))
            if not self.student:
                utils.show_message(self, "Error", "Student profile not found", QMessageBox.Icon.Warning)
                return

            # Populate student info
            self.lrn_edit.setText(self.student.get('student_number', ''))
            full_name = f"{self.student.get('first_name', '')} {self.student.get('last_name', '')}"
            self.name_edit.setText(full_name.strip())
            self.email_edit.setText(self.student.get('email', ''))
            self.phone_edit.setText(self.student.get('phone', ''))
            self.grade_edit.setText(self.student.get('grade_level', ''))
            self.track_edit.setText(self.student.get('track', ''))
            self.strand_edit.setText(self.student.get('strand', ''))

            # Get latest registration
            self.registration = database.get_latest_registration(self.student.get('id'))
            if self.registration:
                status = self.registration.get('status', 'pending').upper()
                if status == 'COMPLETE':
                    color = '#C8E6C9'
                elif status == 'REJECTED':
                    color = '#FFCDD2'
                else:
                    color = '#FFF3CD'
                self.status_label.setText(status)
                self.status_label.setStyleSheet(f"""
                    QLabel {{
                        background: {color};
                        color: #000000;
                        padding: 10px;
                        border-radius: 6px;
                        font-weight: 600;
                        font-size: 16px;
                    }}
                """)

            # Load documents
            self._load_documents()

            # Load photo
            self._load_photo()

        except Exception as e:
            print(f"Error loading data: {e}")
            import traceback
            traceback.print_exc()
            utils.show_message(self, "Error", f"Failed to load data: {e}", QMessageBox.Icon.Critical)

    def _load_documents(self):
        """Load and display documents"""
        try:
            # Clear existing
            while self.docs_layout.count():
                w = self.docs_layout.takeAt(0)
                if w.widget():
                    w.widget().deleteLater()

            docs = database.get_documents(self.student.get('id'))
            if not docs:
                lbl = QLabel("No documents uploaded")
                lbl.setStyleSheet("color: #666;")
                self.docs_layout.addWidget(lbl)
            else:
                for doc in docs:
                    if doc.get('doc_type', '').upper() != 'PHOTO':
                        doc_label = QLabel(f"📄 {doc.get('doc_type')}: {os.path.basename(doc.get('file_path', ''))}")
                        doc_label.setStyleSheet("""
                            QLabel {
                                background: #F6F6F6;
                                padding: 8px;
                                border-radius: 6px;
                                font-size: 12px;
                            }
                        """)
                        self.docs_layout.addWidget(doc_label)
        except Exception as e:
            print(f"Error loading documents: {e}")

    def _load_photo(self):
        """Load student photo"""
        try:
            docs = database.get_documents(self.student.get('id'))
            for doc in docs:
                if doc.get('doc_type', '').upper() == 'PHOTO':
                    path = doc.get('file_path')
                    if path and os.path.exists(path):
                        self.photo_frame.set_image(path)
                        return
        except Exception as e:
            print(f"Error loading photo: {e}")

    def logout_clicked(self):
        """Logout and return to login"""
        if self.app_main:
            self.app_main.show_login()


class PhotoFrame(QWidget):
    """Circular photo frame"""
    def __init__(self):
        super().__init__()
        self.pixmap = None

    def set_image(self, path: str):
        """Set image from path"""
        if path and os.path.exists(path):
            self.pixmap = QPixmap(path)
            self.update()

    def paintEvent(self, event):
        """Draw circular photo"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        size = min(self.width(), self.height())
        cx = self.width() // 2
        cy = self.height() // 2
        radius = size // 2

        if self.pixmap and not self.pixmap.isNull():
            # Circular clip
            path = QPainterPath()
            path.addEllipse(cx - radius, cy - radius, size, size)
            painter.setClipPath(path)

            # Scale and draw image
            scaled = self.pixmap.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            x = (self.width() - scaled.width()) // 2
            y = (self.height() - scaled.height()) // 2
            painter.drawPixmap(x, y, scaled)

            # Border
            painter.setClipping(False)
            painter.setPen(QColor("#808080"))
            painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
            painter.drawEllipse(cx - radius, cy - radius, size, size)
        else:
            # Placeholder
            painter.setBrush(QBrush(QColor("#E3E3E3")))
            painter.setPen(QColor("#808080"))
            painter.drawEllipse(cx - radius, cy - radius, size, size)

