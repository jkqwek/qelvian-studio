from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame
)

from ui.styles.colors import Colors
from ui.components.icons import get_icon


class PlaceholderPage(QWidget):
    def __init__(self, title, description, icon):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(35, 35, 35, 35)

        layout.addStretch()

        card = QFrame()
        card.setMaximumWidth(600)

        card.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.SURFACE};
                border: 1px solid {Colors.BORDER};
                border-radius: 17px;
            }}
        """)

        content = QVBoxLayout(card)
        content.setContentsMargins(30, 30, 30, 30)
        content.setSpacing(14)

        icon_label = QLabel()
        icon_label.setPixmap(
            get_icon(icon, Colors.ACCENT_LIGHT, 36).pixmap(36, 36)
        )

        heading = QLabel(title)
        heading.setStyleSheet("""
            font-size: 24px;
            font-weight: 750;
        """)

        text = QLabel(description)
        text.setWordWrap(True)
        text.setStyleSheet(f"""
            font-size: 13px;
            color: {Colors.TEXT_SECONDARY};
        """)

        status = QLabel("COMING SOON")
        status.setStyleSheet(f"""
            color: {Colors.ACCENT_LIGHT};
            background-color: {Colors.SURFACE_ACTIVE};
            border: none;
            border-radius: 6px;
            padding: 7px 10px;
            font-size: 10px;
            font-weight: 700;
        """)

        content.addWidget(icon_label)
        content.addWidget(heading)
        content.addWidget(text)
        content.addSpacing(8)
        content.addWidget(status)

        layout.addWidget(card, 0)
        layout.addStretch()