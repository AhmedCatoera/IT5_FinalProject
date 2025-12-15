from PyQt6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QHBoxLayout, QFormLayout, QDateEdit, QFrame, QComboBox, QMessageBox,
    QScrollArea, QSizePolicy, QFileDialog
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QPainter, QBrush, QColor, QPixmap
from shs_registration.models.database import create_student_account, save_document
from shs_registration.models.document_storage import save_student_photo, save_student_document, ensure_directories
from shs_registration.models.utils import show_message
import os


class CircleFrame(QFrame):
    """Circular picture placeholder with image display."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.image_path = None
        self.pixmap = None

    def set_image(self, image_path):
        """Set and display image"""
        if image_path and os.path.exists(image_path):
            self.image_path = image_path
            self.pixmap = QPixmap(image_path)
            self.update()  # Trigger repaint

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        size = min(self.width(), self.height())
        center_x = self.width() // 2
        center_y = self.height() // 2
        radius = size // 2

        if self.pixmap and not self.pixmap.isNull():
            # Create circular clipping path using QPainterPath
            from PyQt6.QtGui import QPainterPath
            clip_path = QPainterPath()
            clip_path.addEllipse(center_x - radius, center_y - radius, size, size)
            painter.setClipPath(clip_path)

            # Scale image to fill circle while maintaining aspect ratio
            scaled_pixmap = self.pixmap.scaled(
                size, size,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )
            # Center the image
            x = (self.width() - scaled_pixmap.width()) // 2
            y = (self.height() - scaled_pixmap.height()) // 2
            painter.drawPixmap(x, y, scaled_pixmap)

            # Draw border
            painter.setClipping(False)
            painter.setPen(QColor("#808080"))
            painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
            painter.drawEllipse(center_x - radius, center_y - radius, size, size)
        else:
            # Draw placeholder background
            painter.setBrush(QBrush(QColor("#E3E3E3")))
            painter.setPen(QColor("#808080"))
            painter.drawEllipse(center_x - radius, center_y - radius, size, size)


class StudentRegistrationWindow(QWidget):
    def __init__(self, app_main=None):
        super().__init__()
        self.app_main = app_main
        self.setWindowTitle("Student Registration")
        self.resize(1400, 900)
        self.setMinimumSize(1200, 700)
        self.init_ui()

    def init_ui(self):
        main = QHBoxLayout()
        main.setContentsMargins(40, 30, 40, 30)
        main.setSpacing(30)
        self.setLayout(main)

        # -------------------------------------------------------
        # LEFT PANEL (Scrollable)
        # -------------------------------------------------------
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
        """)

        left_widget = QWidget()
        left = QVBoxLayout(left_widget)
        left.setContentsMargins(20, 20, 20, 20)
        left.setSpacing(25)

        # --- STUDENT INFORMATION ---
        lbl1 = QLabel("STUDENT INFORMATION")
        lbl1.setStyleSheet("font-size: 20px; font-weight: 600; color: #000000; margin-bottom: 10px;")

        form1 = QFormLayout()
        form1.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form1.setSpacing(15)
        form1.setContentsMargins(0, 0, 0, 0)

        input_style = """
            QLineEdit {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 12px;
                padding: 8px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
        """

        self.first = QLineEdit()
        self.first.setMinimumHeight(35)
        self.first.setMaximumWidth(400)
        self.first.setStyleSheet(input_style)
        self.last = QLineEdit()
        self.last.setMinimumHeight(35)
        self.last.setMaximumWidth(400)
        self.last.setStyleSheet(input_style)
        self.middle = QLineEdit()
        self.middle.setMinimumHeight(35)
        self.middle.setMaximumWidth(400)
        self.middle.setStyleSheet(input_style)
        self.suffix = QLineEdit()
        self.suffix.setMinimumHeight(35)
        self.suffix.setMaximumWidth(400)
        self.suffix.setStyleSheet(input_style)
        self.lrn = QLineEdit()
        self.lrn.setMinimumHeight(35)
        self.lrn.setMaximumWidth(400)
        self.lrn.setStyleSheet(input_style)

        form1.addRow("FIRST NAME", self.first)
        form1.addRow("LAST NAME", self.last)
        form1.addRow("MIDDLE NAME", self.middle)
        form1.addRow("SUFFIX (OPTIONAL)", self.suffix)
        form1.addRow("LRN", self.lrn)

        # --- DATE OF BIRTH ---
        lbl2 = QLabel("DATE OF BIRTH")
        lbl2.setStyleSheet("font-size: 20px; font-weight: 600; color: #000000; margin-bottom: 10px;")

        self.birthdate = QDateEdit()
        self.birthdate.setCalendarPopup(True)
        self.birthdate.setDate(QDate(2008, 1, 1))
        self.birthdate.setMinimumHeight(35)
        self.birthdate.setMaximumWidth(400)
        self.birthdate.setStyleSheet("""
            QDateEdit {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 12px;
                padding: 8px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
        """)

        dob_layout = QHBoxLayout()
        dob_layout.addWidget(self.birthdate)

        # --- GRADE LEVEL, STRAND, TRACK ---
        lbl_academic = QLabel("ACADEMIC INFORMATION")
        lbl_academic.setStyleSheet("font-size: 20px; font-weight: 600; color: #000000; margin-bottom: 10px;")

        form_academic = QFormLayout()
        form_academic.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form_academic.setSpacing(15)
        form_academic.setContentsMargins(0, 0, 0, 0)

        self.grade_level = QComboBox()
        self.grade_level.addItems(["Grade 11", "Grade 12"])
        self.grade_level.setMinimumHeight(35)
        self.grade_level.setMaximumWidth(400)
        self.grade_level.setStyleSheet("""
            QComboBox {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 12px;
                padding: 8px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
        """)

        self.track = QComboBox()
        self.track.addItems(["Academic Track", "Technical-Vocational-Livelihood (TVL) Track", "Arts and Design Track", "Sports Track"])
        self.track.setMinimumHeight(35)
        self.track.setMaximumWidth(400)
        self.track.setStyleSheet("""
            QComboBox {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 12px;
                padding: 8px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
        """)
        self.track.currentIndexChanged.connect(self.on_track_changed)

        self.strand = QComboBox()
        self.strand.setMinimumHeight(35)
        self.strand.setMaximumWidth(400)
        self.strand.setStyleSheet("""
            QComboBox {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 12px;
                padding: 8px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
        """)
        self.update_strands()

        form_academic.addRow("GRADE LEVEL", self.grade_level)
        form_academic.addRow("TRACK", self.track)
        form_academic.addRow("STRAND", self.strand)

        # --- CONTACT INFORMATION ---
        lbl3 = QLabel("CONTACT INFORMATION")
        lbl3.setStyleSheet("font-size: 20px; font-weight: 600; color: #000000; margin-bottom: 10px;")

        input_style = """
            QLineEdit {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 12px;
                padding: 8px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
        """

        self.email = QLineEdit()
        self.email.setMinimumHeight(35)
        self.email.setMaximumWidth(400)
        self.email.setStyleSheet(input_style)
        self.contact = QLineEdit()
        self.contact.setMinimumHeight(35)
        self.contact.setMaximumWidth(400)
        self.contact.setStyleSheet(input_style)
        self.address = QLineEdit()
        self.address.setMinimumHeight(35)
        self.address.setMaximumWidth(400)
        self.address.setStyleSheet(input_style)

        form2 = QFormLayout()
        form2.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form2.setSpacing(15)
        form2.setContentsMargins(0, 0, 0, 0)
        form2.addRow("EMAIL", self.email)
        form2.addRow("CONTACT NUMBER", self.contact)
        form2.addRow("ADDRESS", self.address)

        # --- GENDER ---
        lbl_gender = QLabel("GENDER")
        lbl_gender.setStyleSheet("font-size: 20px; font-weight: 600; color: #000000; margin-bottom: 10px;")

        self.gender = QComboBox()
        self.gender.addItems(["Male", "Female", "Other"])
        self.gender.setMinimumHeight(35)
        self.gender.setMaximumWidth(400)
        self.gender.setStyleSheet("""
            QComboBox {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 12px;
                padding: 8px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
        """)

        gender_layout = QHBoxLayout()
        gender_layout.addWidget(self.gender)

        # --- ACCOUNT CREDENTIALS ---
        lbl_account = QLabel("ACCOUNT CREDENTIALS")
        lbl_account.setStyleSheet("font-size: 20px; font-weight: 600; color: #000000;")

        input_style = """
            QLineEdit {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 12px;
                padding: 8px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
        """

        self.username = QLineEdit()
        self.username.setMinimumHeight(35)
        self.username.setMaximumWidth(400)
        self.username.setStyleSheet(input_style)
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setMinimumHeight(35)
        self.password.setMaximumWidth(400)
        self.password.setStyleSheet(input_style)
        self.password_confirm = QLineEdit()
        self.password_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_confirm.setMinimumHeight(35)
        self.password_confirm.setMaximumWidth(400)
        self.password_confirm.setStyleSheet(input_style)

        form_account = QFormLayout()
        form_account.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form_account.setSpacing(15)
        form_account.setContentsMargins(0, 0, 0, 0)
        form_account.addRow("USERNAME", self.username)
        form_account.addRow("PASSWORD", self.password)
        form_account.addRow("CONFIRM PASSWORD", self.password_confirm)

        # --- PARENTS INFORMATION (SIMPLIFIED) ---
        lbl4 = QLabel("PARENT/GUARDIAN INFORMATION")
        lbl4.setStyleSheet("font-size: 20px; font-weight: 600; color: #000000; margin-bottom: 10px;")

        input_style = """
            QLineEdit {
                background: #E3E3E3;
                border: 2px solid #808080;
                border-radius: 12px;
                padding: 8px;
                font-size: 14px;
                font-weight: 600;
                color: #000000;
            }
        """

        self.pfirst = QLineEdit()
        self.pfirst.setMinimumHeight(35)
        self.pfirst.setMaximumWidth(400)
        self.pfirst.setStyleSheet(input_style)
        self.plast = QLineEdit()
        self.plast.setMinimumHeight(35)
        self.plast.setMaximumWidth(400)
        self.plast.setStyleSheet(input_style)
        self.pcontact = QLineEdit()
        self.pcontact.setMinimumHeight(35)
        self.pcontact.setMaximumWidth(400)
        self.pcontact.setStyleSheet(input_style)

        form3 = QFormLayout()
        form3.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form3.setSpacing(15)
        form3.setContentsMargins(0, 0, 0, 0)
        form3.addRow("FIRST NAME", self.pfirst)
        form3.addRow("LAST NAME", self.plast)
        form3.addRow("CONTACT NUMBER", self.pcontact)

        # Add all to LEFT
        left.addWidget(lbl1)
        left.addLayout(form1)
        left.addSpacing(25)

        left.addWidget(lbl2)
        left.addLayout(dob_layout)
        left.addSpacing(25)

        left.addWidget(lbl_gender)
        left.addLayout(gender_layout)
        left.addSpacing(25)

        left.addWidget(lbl_academic)
        left.addLayout(form_academic)
        left.addSpacing(25)

        left.addWidget(lbl3)
        left.addLayout(form2)
        left.addSpacing(25)

        left.addWidget(lbl4)
        left.addLayout(form3)
        left.addSpacing(25)

        left.addWidget(lbl_account)
        left.addLayout(form_account)
        left.addStretch()

        scroll_area.setWidget(left_widget)

        # -------------------------------------------------------
        # RIGHT PANEL (DOCUMENTS)
        # -------------------------------------------------------
        right_widget = QWidget()
        right = QVBoxLayout(right_widget)
        right.setContentsMargins(20, 20, 20, 20)
        right.setSpacing(20)

        lbl_docs = QLabel("STUDENT DOCUMENTS")
        lbl_docs.setStyleSheet("font-size: 20px; font-weight: 600; color: #000000;")

        self.pic = CircleFrame()
        self.pic.setFixedSize(150, 150)
        self.photo_path = None

        # Upload picture button
        btn_pic = QPushButton("UPLOAD PICTURE")
        btn_pic.setStyleSheet("""
            QPushButton {
                background: #E3E3E3;
                border: 2px solid #808080;
                padding: 8px 16px;
                border-radius: 12px;
                font-weight: 600;
                color: #000000;
            }
            QPushButton:hover {
                background: #d0d0d0;
            }
        """)
        btn_pic.clicked.connect(self.upload_photo)

        # Document upload rows with clean styling
        self.documents = {}

        def doc_row(name, doc_key):
            row = QHBoxLayout()
            entry = QLineEdit()
            entry.setReadOnly(True)
            entry.setPlaceholderText("No file selected")
            entry.setStyleSheet("""
                QLineEdit {
                    background: #E3E3E3;
                    border: 2px solid #808080;
                    border-radius: 10px;
                    padding: 6px;
                    font-weight: 600;
                    color: #000000;
                }
            """)

            btn = QPushButton("UPLOAD")
            btn.setStyleSheet("""
                QPushButton {
                    background: #E3E3E3;
                    border: 2px solid #808080;
                    font-weight: 600;
                    color: #000000;
                    border-radius: 10px;
                    padding: 6px 12px;
                }
                QPushButton:hover {
                    background: #d0d0d0;
                }
            """)
            btn.clicked.connect(lambda: self.upload_document(doc_key, entry))

            self.documents[doc_key] = {'entry': entry, 'path': None}
            row.addWidget(QLabel(name))
            row.addWidget(entry)
            row.addWidget(btn)
            return row

        doc1 = doc_row("FORM 137", "form137")
        doc2 = doc_row("REPORT CARD", "report_card")
        doc3 = doc_row("BIRTH CERTIFICATE", "birth_certificate")
        doc4 = doc_row("GOOD MORAL", "good_moral")

        # Buttons: more visible, high contrast
        btn_area = QHBoxLayout()
        cancel = QPushButton("CANCEL")
        submit = QPushButton("SUBMIT")

        cancel.setStyleSheet("""
            QPushButton {
                background: #E3E3E3;
                border: 2px solid #808080;
                padding: 8px 20px;
                font-weight: 600;
                color: #000000;
                border-radius: 12px;
            }
            QPushButton:hover {
                background: #d0d0d0;
            }
        """)

        submit.setStyleSheet("""
            QPushButton {
                background: #808080;
                color: #000000;
                padding: 8px 24px;
                font-weight: 600;
                border-radius: 12px;
            }
            QPushButton:hover {
                background: #6d6d6d;
            }
        """)

        cancel.clicked.connect(self.cancel_clicked)
        submit.clicked.connect(self.submit_clicked)

        btn_area.addWidget(cancel)
        btn_area.addWidget(submit)

        # Build Right Panel
        right.addWidget(lbl_docs)
        right.addSpacing(20)
        right.addWidget(self.pic, alignment=Qt.AlignmentFlag.AlignCenter)
        right.addWidget(btn_pic, alignment=Qt.AlignmentFlag.AlignCenter)
        right.addSpacing(30)
        right.addLayout(doc1)
        right.addLayout(doc2)
        right.addLayout(doc3)
        right.addLayout(doc4)
        right.addStretch()
        right.addLayout(btn_area)

        main.addWidget(scroll_area, 3)
        main.addWidget(right_widget, 2)

    def update_strands(self):
        """Update strand options based on selected track"""
        track = self.track.currentText()
        self.strand.clear()

        if track == "Academic Track":
            strands = [
                "Accountancy, Business and Management (ABM)",
                "Humanities and Social Sciences (HUMSS)",
                "Science, Technology, Engineering and Mathematics (STEM)",
                "General Academic Strand (GAS)"
            ]
        elif track == "Technical-Vocational-Livelihood (TVL) Track":
            strands = [
                "Agri-Fishery Arts",
                "Home Economics",
                "Industrial Arts",
                "Information and Communications Technology (ICT)"
            ]
        elif track == "Arts and Design Track":
            strands = [
                "Media Arts",
                "Visual Arts",
                "Performing Arts"
            ]
        elif track == "Sports Track":
            strands = [
                "Sports"
            ]
        else:
            strands = []

        self.strand.addItems(strands)

    def on_track_changed(self):
        """Handle track selection change"""
        self.update_strands()

    def upload_photo(self):
        """Handle photo upload"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Photo", "",
            "Image Files (*.jpg *.jpeg *.png *.gif *.bmp);;All Files (*)"
        )
        if file_path:
            self.photo_path = file_path
            # Display preview in circle
            self.pic.set_image(file_path)

    def upload_document(self, doc_key, entry_widget):
        """Handle document upload"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, f"Select {doc_key.replace('_', ' ').title()}", "",
            "Document Files (*.pdf *.jpg *.jpeg *.png *.doc *.docx);;All Files (*)"
        )
        if file_path:
            self.documents[doc_key]['path'] = file_path
            filename = os.path.basename(file_path)
            entry_widget.setText(filename)
            entry_widget.setStyleSheet("""
                QLineEdit {
                    background: #E3E3E3;
                    border: 2px solid #808080;
                    border-radius: 10px;
                    padding: 6px;
                    font-weight: 600;
                    color: #000000;
                }
            """)

    def cancel_clicked(self):
        if self.app_main:
            self.app_main.show_login()

    def submit_clicked(self):
        # Validate required fields
        if not all([
            self.first.text().strip(),
            self.last.text().strip(),
            self.lrn.text().strip(),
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

        # Prepare student data
        student_data = {
            'LRN': self.lrn.text().strip(),
            'FirstName': self.first.text().strip(),
            'LastName': self.last.text().strip(),
            'Birthdate': self.birthdate.date().toString('yyyy-MM-dd'),
            'Gender': self.gender.currentText(),
            'Address': self.address.text().strip() or 'N/A',
            'Email': self.email.text().strip() or '',
            'Contact': self.contact.text().strip() or '',
            'GradeLevel': self.grade_level.currentText(),
            'Track': self.track.currentText(),
            'Strand': self.strand.currentText() if self.strand.count() > 0 else 'N/A',
            'ParentFirstName': self.pfirst.text().strip() or 'N/A',
            'ParentLastName': self.plast.text().strip() or 'N/A',
            'ParentContact': self.pcontact.text().strip() or 'N/A'
        }

        # Create student account (returns success, message, student_id)
        success, message, student_id = create_student_account(
            self.username.text().strip(),
            self.password.text(),
            student_data
        )

        if not success:
            show_message(self, "Error", f"Failed to create account: {message}", QMessageBox.Icon.Critical)
            return

        # Student ID is returned from create_student_account
        if not student_id:
            show_message(self, "Error", "Failed to retrieve student ID after account creation.", QMessageBox.Icon.Critical)
            return

        # Save photo if uploaded
        if self.photo_path:
            ensure_directories()
            photo_success, photo_msg, saved_photo_path = save_student_photo(self.photo_path, student_id)
            if photo_success:
                save_document(student_id, 'PHOTO', saved_photo_path)

        # Save documents if uploaded
        doc_types = {
            'form137': 'FORM 137',
            'report_card': 'REPORT CARD',
            'birth_certificate': 'BIRTH CERTIFICATE',
            'good_moral': 'GOOD MORAL'
        }

        for doc_key, doc_type in doc_types.items():
            if doc_key in self.documents and self.documents[doc_key]['path']:
                doc_path = self.documents[doc_key]['path']
                ensure_directories()
                doc_success, doc_msg, saved_doc_path = save_student_document(
                    doc_path, student_id, doc_type
                )
                if doc_success:
                    save_document(student_id, doc_type, saved_doc_path)

        show_message(self, "Success",
                    "Student account and registration created successfully!\n"
                    "You can now log in with your credentials.",
                    QMessageBox.Icon.Information)
        if self.app_main:
            self.app_main.show_login()
