"""Three quick smoke tests:
- test_db_connection
- test_create_account
- test_window_instantiation (no event loop)
"""

import uuid

from shs_registration.controllers.main_controller import MainController
from shs_registration.db import connection


def test_db_connection():
    ok, msg = connection.test_connection()
    print('DB connection:', ok, msg)
    return ok


def test_create_account():
    ctrl = MainController()
    uname = 'smoke_' + uuid.uuid4().hex[:8]
    new_id = ctrl.create_account(uname, 'hash-placeholder', 'registrar')
    print('Created account id:', new_id)
    fetched = ctrl.get_account(new_id)
    print('Fetched account:', fetched)
    return new_id is not None and fetched is not None


def test_window_instantiation():
    # just ensure the window can be instantiated without running the event loop
    ctrl = MainController()
    # ensure a QApplication exists (required before creating QWidget)
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    from shs_registration.views.main_window import MainWindow
    win = MainWindow(ctrl)
    print('Window created:', type(win))
    return True


if __name__ == '__main__':
    print('DB test ->', test_db_connection())
    print('Create account ->', test_create_account())
    print('Window instantiate ->', test_window_instantiation())
