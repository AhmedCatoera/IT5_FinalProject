import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from PyQt6.QtWidgets import QApplication
from shs_registration.main import AppMain

app = QApplication([])
app_main = AppMain()
# show login
app_main.show_login()
print('Login window shown')
# show account type selection
app_main.show_account_type_selection()
print('Account type selection shown')
# show student registration
app_main.show_student_registration()
print('Student registration shown')
# show registrar registration
app_main.show_registrar_registration()
print('Registrar registration shown')
print('UI instantiation smoke done')

