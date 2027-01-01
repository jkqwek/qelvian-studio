import sys

from PySide6.QtWidgets import QApplication

from app.application import create_application


def main():
    app = create_application()

    window = app.main_window
    window.show()

    sys.exit(app.qt_app.exec())


if __name__ == "__main__":
    main()