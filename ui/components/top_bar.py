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

        self.setFixedHeight(72)
        self.setup_ui()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(27, 0, 27, 0)
        layout.setSpacing(11)

        self.page_title = QLabel("Dashboard")
        self.page_title.setStyleSheet("""
            font-size: 17px;
            font-weight: 750;
        """)

        layout.addWidget(self.page_title)
        layout.addStretch()

        search = QLineEdit()
        search.setPlaceholderText("Search anything...")
        search.setFixedWidth(215)
        search.setFixedHeight(38)
        search.addAction(
            get_icon("search", Colors.TEXT_MUTED),
            QLineEdit.ActionPosition.LeadingPosition
        )

        open_button = QPushButton("Open")
        open_button.setIcon(get_icon("folder", Colors.TEXT_SECONDARY))
        open_button.setIconSize(QSize(16, 16))
        open_button.setCursor(Qt.CursorShape.PointingHandCursor)
        open_button.clicked.connect(self.open_project_clicked.emit)

        save_button = QPushButton("Save")
        save_button.setIcon(get_icon("save", Colors.TEXT_SECONDARY))
        save_button.setIconSize(QSize(16, 16))
        save_button.setCursor(Qt.CursorShape.PointingHandCursor)
        save_button.clicked.connect(self.save_project_clicked.emit)

        new_button = QPushButton("New project")
        new_button.setIcon(get_icon("plus", "#FFFFFF"))
        new_button.setIconSize(QSize(16, 16))
        new_button.setCursor(Qt.CursorShape.PointingHandCursor)
        new_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {Colors.ACCENT};
                color: white;
                border-radius: 9px;
                padding: 10px 15px;
                font-weight: 650;
            }}

            QPushButton:hover {{
                background-color: {Colors.ACCENT_HOVER};
            }}
        """)
        new_button.clicked.connect(self.new_project_clicked.emit)

        layout.addWidget(search)
        layout.addWidget(open_button)
        layout.addWidget(save_button)
        layout.addWidget(new_button)

    def set_title(self, title):
        self.page_title.setText(title)