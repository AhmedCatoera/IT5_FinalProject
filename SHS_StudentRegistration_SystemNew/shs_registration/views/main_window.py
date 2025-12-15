from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QLabel, QHBoxLayout, QStackedWidget
from PyQt6.QtGui import QPalette, QColor


class MainWindow(QMainWindow):
    def __init__(self, controller, app_main=None):
        super().__init__()
        self.controller = controller
        self.app_main = app_main

        self.setWindowTitle('SHS Registration - Prototype')
        self._build_ui()

        # pages map for stacked widget
        self.pages = {}

    def _build_ui(self):
        central = QWidget()
        main_layout = QHBoxLayout()

        # Left panel: small status / controls (cleaned up - removed test button and status label)
        left_panel = QVBoxLayout()
        # Optionally place a logo or small controls here
        # logo_label = QLabel()
        # logo_label.setObjectName('logo')
        # left_panel.addWidget(logo_label)
        left_panel.addStretch()

        # Right panel: stacked pages
        self.stack = QStackedWidget()

        main_layout.addLayout(left_panel, 1)
        main_layout.addWidget(self.stack, 4)

        central.setLayout(main_layout)
        self.setCentralWidget(central)

    # Public API to manage pages
    def add_page(self, name: str, widget: QWidget):
        """Add a page to the stacked widget. If a page with the same name
        exists it will be replaced."""
        # remove existing page with same name
        if name in self.pages:
            old_widget = self.pages[name]
            try:
                idx = self.stack.indexOf(old_widget)
                if idx != -1:
                    self.stack.removeWidget(old_widget)
            except Exception:
                pass
        self.pages[name] = widget
        self.stack.addWidget(widget)

    def show_page(self, name: str):
        """Show a previously added page by name."""
        w = self.pages.get(name)
        if not w:
            raise KeyError(f"Page not found: {name}")
        self.stack.setCurrentWidget(w)

    def on_test_db(self):
        # kept for compatibility if controller calls it elsewhere; no-op now
        try:
            ok, msg = self.controller.test_db()
            if ok:
                pass
        except Exception:
            pass
