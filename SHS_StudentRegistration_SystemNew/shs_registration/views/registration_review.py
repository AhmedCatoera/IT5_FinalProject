"""
Registration Review Window for Registrars
Shows student data and allows accept/reject/delete
"""

from PyQt6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QScrollArea, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QPainter, QBrush, QColor, QPainterPath
from shs_registration.models import database, utils
import os
import sys


class RegistrationReviewWindow(QWidget):
    def __init__(self, parent=None, registration_id: int = None, user: dict = None):
        super().__init__()
        self.parent = parent
        self.user = user
        self.registration_id = registration_id
        self.student_id = None

        self.setWindowTitle(f"Review Registration #{registration_id}")
        self.resize(1400, 800)
        self.init_ui()
        self.load_data()

    def init_ui(self):
        """Initialize UI"""
        main = QHBoxLayout()
        main.setContentsMargins(30, 30, 30, 30)
        main.setSpacing(30)
        self.setLayout(main)

        # LEFT: Student Info (Scrollable)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        info_widget = QWidget()
        info_layout = QVBoxLayout(info_widget)
        info_layout.setSpacing(25)

        # Student Information Section
        info_layout.addWidget(self._create_section_header("STUDENT INFORMATION"))

        self.lrn_edit = self._create_readonly_field()
        self.first_edit = self._create_readonly_field()
        self.last_edit = self._create_readonly_field()

        info_layout.addLayout(self._create_form_row("LRN", self.lrn_edit))
        info_layout.addLayout(self._create_form_row("FIRST NAME", self.first_edit))
        info_layout.addLayout(self._create_form_row("LAST NAME", self.last_edit))

        # Date of Birth
        info_layout.addWidget(self._create_section_header("DATE OF BIRTH"))
        self.dob_edit = self._create_readonly_field()
        info_layout.addWidget(self.dob_edit)

        # Academic Information
        info_layout.addWidget(self._create_section_header("ACADEMIC INFORMATION"))

        self.grade_edit = self._create_readonly_field()
        self.track_edit = self._create_readonly_field()
        self.strand_edit = self._create_readonly_field()

        info_layout.addLayout(self._create_form_row("GRADE LEVEL", self.grade_edit))
        info_layout.addLayout(self._create_form_row("TRACK", self.track_edit))
        info_layout.addLayout(self._create_form_row("STRAND", self.strand_edit))

        # Contact Information
        info_layout.addWidget(self._create_section_header("CONTACT INFORMATION"))

        self.email_edit = self._create_readonly_field()
        self.phone_edit = self._create_readonly_field()
        self.address_edit = self._create_readonly_field()

        info_layout.addLayout(self._create_form_row("EMAIL", self.email_edit))
        info_layout.addLayout(self._create_form_row("PHONE", self.phone_edit))
        info_layout.addLayout(self._create_form_row("ADDRESS", self.address_edit))

        # Documents
        info_layout.addWidget(self._create_section_header("DOCUMENTS"))
        self.docs_layout = QVBoxLayout()
        info_layout.addLayout(self.docs_layout)

        info_layout.addStretch()

        scroll.setWidget(info_widget)
        main.addWidget(scroll, 3)

        # RIGHT: Photo and Buttons
        right_layout = QVBoxLayout()

        # Photo
        right_layout.addWidget(QLabel("STUDENT PHOTO"), alignment=Qt.AlignmentFlag.AlignCenter)
        self.photo_frame = PhotoFrame()
        self.photo_frame.setFixedSize(200, 200)
        right_layout.addWidget(self.photo_frame, alignment=Qt.AlignmentFlag.AlignCenter)

        right_layout.addStretch()

        # Buttons
        self.btn_accept = QPushButton("ACCEPT")
        self.btn_accept.setStyleSheet("""
            QPushButton {
                background: #90EE90;
                color: #000000;
                padding: 10px 20px;
                font-weight: 600;
                border-radius: 10px;
                border: 2px solid #7CB342;
            }
            QPushButton:hover { background: #7CCD7C; }
        """)
        self.btn_accept.clicked.connect(self.accept_clicked)

        self.btn_reject = QPushButton("REJECT")
        self.btn_reject.setStyleSheet("""
            QPushButton {
                background: #FFB6C1;
                color: #000000;
                padding: 10px 20px;
                font-weight: 600;
                border-radius: 10px;
                border: 2px solid #FF69B4;
            }
            QPushButton:hover { background: #FFA0B8; }
        """)
        self.btn_reject.clicked.connect(self.reject_clicked)

        self.btn_delete = QPushButton("DELETE")
        self.btn_delete.setStyleSheet("""
            QPushButton {
                background: #FF6B6B;
                color: white;
                padding: 10px 20px;
                font-weight: 600;
                border-radius: 10px;
                border: 2px solid #FF5252;
            }
            QPushButton:hover { background: #FF5252; }
        """)
        self.btn_delete.clicked.connect(self.delete_clicked)

        self.btn_close = QPushButton("CLOSE")
        self.btn_close.setStyleSheet("""
            QPushButton {
                background: #E3E3E3;
                color: #000000;
                padding: 10px 20px;
                font-weight: 600;
                border-radius: 10px;
                border: 2px solid #808080;
            }
            QPushButton:hover { background: #d0d0d0; }
        """)
        self.btn_close.clicked.connect(self.close)

        right_layout.addWidget(self.btn_accept)
        right_layout.addWidget(self.btn_reject)
        right_layout.addWidget(self.btn_delete)
        right_layout.addWidget(self.btn_close)

        main.addLayout(right_layout, 1)

    def _create_section_header(self, text: str) -> QLabel:
        """Create section header"""
        lbl = QLabel(text)
        lbl.setStyleSheet("font-size: 18px; font-weight: 700; color: #000000; margin-top: 10px;")
        return lbl

    def _create_readonly_field(self) -> QLineEdit:
        """Create readonly text field"""
        field = QLineEdit()
        field.setReadOnly(True)
        field.setStyleSheet("""
            QLineEdit {
                background: #F6F6F6;
                border: 1px solid #9a9a9a;
                border-radius: 6px;
                padding: 6px 8px;
                font-size: 13px;
                font-weight: 600;
                color: #111111;
            }
        """)
        return field

    def _create_form_row(self, label: str, field: QLineEdit) -> QHBoxLayout:
        """Create form row"""
        row = QHBoxLayout()
        lbl = QLabel(label)
        lbl.setFixedWidth(120)
        lbl.setStyleSheet("font-weight: 600;")
        row.addWidget(lbl)
        row.addWidget(field)
        return row

    def load_data(self):
        """Load registration and student data"""
        try:
            # Get registration
            reg = database.get_registration_by_id(self.registration_id)
            if not reg:
                utils.show_message(self, "Error", "Registration not found", QMessageBox.Icon.Warning)
                self.close()
                return

            self.student_id = reg.get('student_id')

            # Get student
            student = database.get_student_by_id(self.student_id)
            if not student:
                utils.show_message(self, "Error", "Student not found", QMessageBox.Icon.Warning)
                self.close()
                return

            # Populate fields
            self.lrn_edit.setText(student.get('student_number', ''))
            self.first_edit.setText(student.get('first_name', ''))
            self.last_edit.setText(student.get('last_name', ''))
            self.dob_edit.setText(str(student.get('dob', '')))
            self.grade_edit.setText(student.get('grade_level', ''))
            self.track_edit.setText(student.get('track', ''))
            self.strand_edit.setText(student.get('strand', ''))
            self.email_edit.setText(student.get('email', ''))
            self.phone_edit.setText(student.get('phone', ''))
            self.address_edit.setText(student.get('address', ''))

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
        """Load documents"""
        try:
            # Clear
            while self.docs_layout.count():
                w = self.docs_layout.takeAt(0)
                if w.widget():
                    w.widget().deleteLater()

            docs = database.get_documents(self.student_id)
            if not docs:
                lbl = QLabel("No documents")
                self.docs_layout.addWidget(lbl)
            else:
                for doc in docs:
                    if doc.get('doc_type', '').upper() != 'PHOTO':
                        row = QHBoxLayout()

                        doc_label = QLabel(doc.get('doc_type', ''))
                        doc_label.setFixedWidth(120)

                        path_field = QLineEdit()
                        path_field.setReadOnly(True)
                        path_field.setText(os.path.basename(doc.get('file_path', '')))
                        path_field.setStyleSheet("""
                            QLineEdit {
                                background: #F6F6F6;
                                border: 1px solid #9a9a9a;
                                border-radius: 6px;
                                padding: 6px 8px;
                                font-size: 12px;
                            }
                        """)

                        open_btn = QPushButton("OPEN")
                        open_btn.setStyleSheet("""
                            QPushButton {
                                background: #E3E3E3;
                                border: 2px solid #808080;
                                padding: 6px 12px;
                                font-weight: 600;
                                border-radius: 6px;
                            }
                            QPushButton:hover { background: #d0d0d0; }
                        """)
                        open_btn.setFixedWidth(70)
                        open_btn.clicked.connect(lambda checked, path=doc.get('file_path'): self.open_document(path))

                        row.addWidget(doc_label)
                        row.addWidget(path_field)
                        row.addWidget(open_btn)

                        self.docs_layout.addLayout(row)
        except Exception as e:
            print(f"Error loading documents: {e}")

    def _load_photo(self):
        """Load photo"""
        try:
            docs = database.get_documents(self.student_id)
            for doc in docs:
                if doc.get('doc_type', '').upper() == 'PHOTO':
                    path = doc.get('file_path')
                    if path and os.path.exists(path):
                        self.photo_frame.set_image(path)
                        return
        except Exception as e:
            print(f"Error loading photo: {e}")

    def open_document(self, path: str):
        """Open document with system viewer"""
        if not path or not os.path.exists(path):
            utils.show_message(self, "Error", "File not found", QMessageBox.Icon.Warning)
            return

        try:
            if sys.platform.startswith('win'):
                os.startfile(path)
            else:
                import subprocess
                subprocess.Popen(['xdg-open', path])
        except Exception as e:
            utils.show_message(self, "Error", f"Cannot open file: {e}", QMessageBox.Icon.Warning)

    def accept_clicked(self):
        """Accept registration"""
        reply = QMessageBox.question(
            self, "Confirm Accept",
            "Accept this registration?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        success, msg = database.update_registration_status(
            self.registration_id,
            'complete',
            f'Approved by {self.user.get("username", "registrar")}'
        )

        if success:
            utils.show_message(self, "Success", "Registration accepted", QMessageBox.Icon.Information)
            self._refresh_parent()
            self.close()
        else:
            utils.show_message(self, "Error", msg, QMessageBox.Icon.Critical)

    def reject_clicked(self):
        """Reject registration"""
        reply = QMessageBox.question(
            self, "Confirm Reject",
            "Reject this registration?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        success, msg = database.update_registration_status(
            self.registration_id,
            'rejected',
            f'Rejected by {self.user.get("username", "registrar")}'
        )

        if success:
            utils.show_message(self, "Success", "Registration rejected", QMessageBox.Icon.Information)
            self._refresh_parent()
            self.close()
        else:
            utils.show_message(self, "Error", msg, QMessageBox.Icon.Critical)

    def delete_clicked(self):
        """Delete registration"""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Delete this registration permanently?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        success, msg = database.delete_registration(self.registration_id)

        if success:
            utils.show_message(self, "Success", "Registration deleted", QMessageBox.Icon.Information)
            self._refresh_parent()
            self.close()
        else:
            utils.show_message(self, "Error", msg, QMessageBox.Icon.Critical)

    def _refresh_parent(self):
        """Refresh parent dashboard"""
        try:
            if self.parent and hasattr(self.parent, 'load_registrations'):
                self.parent.load_registrations()
        except:
            pass


class PhotoFrame(QWidget):
    """Circular photo frame"""
    def __init__(self):
        super().__init__()
        self.pixmap = None

    def set_image(self, path: str):
        """Set image"""
        if path and os.path.exists(path):
            self.pixmap = QPixmap(path)
            self.update()

    def paintEvent(self, event):
        """Draw circle"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        size = min(self.width(), self.height())
        cx = self.width() // 2
        cy = self.height() // 2
        radius = size // 2

        if self.pixmap and not self.pixmap.isNull():
            # Clip
            path = QPainterPath()
            path.addEllipse(cx - radius, cy - radius, size, size)
            painter.setClipPath(path)

            # Draw image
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

