from PyQt6.QtWidgets import QMessageBox


def show_message(parent, title: str, message: str, icon: QMessageBox.Icon = QMessageBox.Icon.Information):
    msg = QMessageBox(parent)
    msg.setWindowTitle(title)
    msg.setText(message)
    msg.setIcon(icon)
    msg.exec()

