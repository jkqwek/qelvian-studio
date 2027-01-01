from PySide6.QtWidgets import QApplication

from app.main_window import MainWindow
from ui.styles.theme import apply_theme


class QelvianApplication:
    def __init__(self):
        self.qt_app = QApplication.instance() or QApplication([])
        self.qt_app.setApplicationName("Qelvian Studio")
        self.qt_app.setOrganizationName("Qelvian")

        apply_theme(self.qt_app)

        self.main_window = MainWindow()


def create_application():
    return QelvianApplication()