from PySide6.QtCore import Signal, Qt, QSize
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit
)

from ui.styles.colors import Colors
from ui.components.icons import get_icon


class TopBar(QWidget):
    new_project_clicked = Signal()
    open_project_clicked = Signal()
    save_project_clicked = Signal()

    def __init__(self):
        super().__init__()

        self.setFixedHeight(82)
        self.setup_ui()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(27, 0, 27, 0)
        layout.setSpacing(13)

        self.page_title = QLabel("Dashboard")
        self.page_title.hide()

        # Search
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search anything...")
        self.search.setFixedSize(290, 44)

        self.search.addAction(
            get_icon("search", Colors.TEXT_MUTED),
            QLineEdit.ActionPosition.LeadingPosition
        )

        self.search.setStyleSheet(f"""
            QLineEdit {{
                background-color: {Colors.SURFACE};
                color: {Colors.TEXT};
                border: 1px solid {Colors.BORDER};
                border-radius: 12px;
                padding: 0 14px;
                font-size: 15px;
                selection-background-color: {Colors.ACCENT};
            }}

            QLineEdit:hover {{
                border-color: {Colors.ACCENT};
            }}

            QLineEdit:focus {{
                border: 1px solid {Colors.ACCENT};
                background-color: {Colors.SURFACE_HOVER};
            }}
        """)

        layout.addWidget(self.search)
        layout.addStretch()

        # Open project
        open_button = QPushButton()
        open_button.setIcon(
            get_icon("folder", Colors.ACCENT_LIGHT)
        )
        open_button.setIconSize(QSize(23, 23))
        open_button.setFixedSize(48, 48)
        open_button.setCursor(Qt.CursorShape.PointingHandCursor)
        open_button.setToolTip("Open project")
        open_button.clicked.connect(
            self.open_project_clicked.emit
        )

        open_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {Colors.SURFACE};
                border: 1px solid {Colors.BORDER};
                border-radius: 13px;
            }}

            QPushButton:hover {{
                background-color: {Colors.SURFACE_HOVER};
                border-color: {Colors.ACCENT};
            }}

            QPushButton:pressed {{
                background-color: {Colors.SURFACE_ACTIVE};
            }}
        """)

        # Save project
        save_button = QPushButton()
        save_button.setIcon(
            get_icon("save", Colors.ACCENT_LIGHT)
        )
        save_button.setIconSize(QSize(23, 23))
        save_button.setFixedSize(48, 48)
        save_button.setCursor(Qt.CursorShape.PointingHandCursor)
        save_button.setToolTip("Save project")
        save_button.clicked.connect(
            self.save_project_clicked.emit
        )

        save_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {Colors.SURFACE};
                border: 1px solid {Colors.BORDER};
                border-radius: 13px;
            }}

            QPushButton:hover {{
                background-color: {Colors.SURFACE_HOVER};
                border-color: {Colors.ACCENT};
            }}

            QPushButton:pressed {{
                background-color: {Colors.SURFACE_ACTIVE};
            }}
        """)

        # New project
        new_button = QPushButton("New project")
        new_button.setIcon(
            get_icon("plus", "#071522")
        )
        new_button.setIconSize(QSize(18, 18))
        new_button.setFixedSize(155, 48)
        new_button.setCursor(Qt.CursorShape.PointingHandCursor)

        new_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {Colors.ACCENT};
                color: #071522;
                border: none;
                border-radius: 12px;
                padding: 0 15px;
                font-size: 13px;
                font-weight: 700;
            }}

            QPushButton:hover {{
                background-color: {Colors.ACCENT_HOVER};
            }}

            QPushButton:pressed {{
                background-color: #3199D5;
            }}
        """)

        new_button.clicked.connect(
            self.new_project_clicked.emit
        )

        layout.addWidget(open_button)
        layout.addWidget(save_button)
        layout.addWidget(new_button)

    def set_title(self, title):
        self.page_title.setText(title)