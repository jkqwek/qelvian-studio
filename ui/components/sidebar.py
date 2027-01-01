from pathlib import Path

from PySide6.QtCore import Signal, Qt, QSize
from PySide6.QtGui import QPixmap, QPainter, QColor
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFrame
)

from ui.styles.colors import Colors
from ui.components.icons import get_icon


PROJECT_ROOT = Path(__file__).resolve().parents[2]
IMAGES_DIR = PROJECT_ROOT / "assets" / "images"


class Sidebar(QWidget):
    page_changed = Signal(str)

    def __init__(self):
        super().__init__()

        self.setObjectName("Sidebar")
        self.setFixedWidth(248)

        self.buttons = {}

        self.background_pixmap = QPixmap(
            str(IMAGES_DIR / "sidebar-background.png")
        )

        self.setup_ui()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        if not self.background_pixmap.isNull():
            scaled = self.background_pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )

            x = (self.width() - scaled.width()) // 2
            y = (self.height() - scaled.height()) // 2

            painter.drawPixmap(x, y, scaled)

        else:
            painter.fillRect(self.rect(), QColor(Colors.SIDEBAR))

        # Затемнение фона для читаемости элементов
        painter.fillRect(
            self.rect(),
            QColor(16, 14, 25, 165)
        )

        painter.end()

    def setup_ui(self):
        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground,
            False
        )

        self.setStyleSheet(f"""
            QWidget#Sidebar {{
                background: transparent;
                border-right: 1px solid {Colors.BORDER};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 21, 15, 17)
        layout.setSpacing(7)

        # Логотип и название

        brand = QHBoxLayout()
        brand.setSpacing(11)

        logo = QLabel()
        logo.setFixedSize(39, 39)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setStyleSheet("background: transparent;")

        logo_path = IMAGES_DIR / "logo.png"
        logo_pixmap = QPixmap(str(logo_path))

        if not logo_pixmap.isNull():
            logo.setPixmap(
                logo_pixmap.scaled(
                    QSize(39, 39),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )
        else:
            logo.setText("Q")
            logo.setStyleSheet(f"""
                background-color: {Colors.ACCENT};
                color: white;
                border-radius: 11px;
                font-size: 23px;
                font-weight: 800;
            """)

        brand_text = QVBoxLayout()
        brand_text.setSpacing(2)

        name = QLabel("Qelvian")
        name.setStyleSheet("""
            background: transparent;
            font-size: 18px;
            font-weight: 750;
            color: #F4F2FA;
        """)

        version = QLabel("STUDIO  /  BETA")
        version.setStyleSheet(f"""
            background: transparent;
            color: {Colors.TEXT_MUTED};
            font-size: 10px;
            font-weight: 650;
            letter-spacing: 1.5px;
        """)

        brand_text.addWidget(name)
        brand_text.addWidget(version)

        brand.addWidget(logo)
        brand.addLayout(brand_text)
        brand.addStretch()

        layout.addLayout(brand)
        layout.addSpacing(32)

        # Навигация

        self.add_section_label(layout, "WORKSPACE")

        self.add_navigation(layout, "dashboard", "Dashboard")
        self.add_navigation(layout, "designer", "UI Designer")
        self.add_navigation(layout, "database", "Database")
        self.add_navigation(layout, "logic", "Logic Designer")
        self.add_navigation(layout, "preview", "Preview")

        layout.addSpacing(25)

        self.add_section_label(layout, "GENERAL")

        self.add_navigation(layout, "settings", "Settings")

        layout.addStretch()

        separator = QFrame()
        separator.setFixedHeight(1)
        separator.setStyleSheet(
            f"background-color: {Colors.BORDER};"
        )

        layout.addWidget(separator)
        layout.addSpacing(13)

        footer = QHBoxLayout()
        footer.setSpacing(10)

        footer_icon = QLabel()
        footer_icon.setPixmap(
            get_icon(
                "sparkles",
                Colors.ACCENT_LIGHT
            ).pixmap(18, 18)
        )
        footer_icon.setStyleSheet("background: transparent;")

        footer_text = QLabel("Qelvian Studio")
        footer_text.setStyleSheet(f"""
            background: transparent;
            color: {Colors.TEXT_SECONDARY};
            font-size: 13px;
        """)

        footer.addWidget(footer_icon)
        footer.addWidget(footer_text)
        footer.addStretch()

        layout.addLayout(footer)

        self.set_active("dashboard")

    def add_section_label(self, layout, text):
        label = QLabel(text)
        label.setStyleSheet(f"""
            background: transparent;
            color: {Colors.TEXT_MUTED};
            font-size: 11px;
            font-weight: 750;
            letter-spacing: 1.4px;
            padding-left: 10px;
            padding-bottom: 5px;
        """)

        layout.addWidget(label)

    def add_navigation(self, layout, key, text):
        button = QPushButton(text)

        button.setIcon(get_icon(key, Colors.TEXT_SECONDARY, 19))
        button.setIconSize(QSize(19, 19))

        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setMinimumHeight(45)
        button.setCheckable(True)

        button.setStyleSheet(f"""
            QPushButton {{
                text-align: left;
                padding: 0 12px;
                border-radius: 9px;
                color: {Colors.TEXT_SECONDARY};
                background-color: transparent;
                border: 1px solid transparent;
                font-size: 14px;
                font-weight: 500;
                spacing: 12px;
            }}

            QPushButton:hover {{
                background-color: rgba(72, 184, 245, 35);
                color: {Colors.TEXT};
            }}

            QPushButton:checked {{
                background-color: rgba(72, 184, 245, 48);
                color: {Colors.ACCENT_LIGHT};
                border: 1px solid rgba(72, 184, 245, 90);
                font-weight: 650;
            }}
        """)

        button.clicked.connect(
            lambda checked=False, page=key: self.select_page(page)
        )

        self.buttons[key] = button
        layout.addWidget(button)

    def select_page(self, page):
        self.set_active(page)
        self.page_changed.emit(page)

    def set_active(self, page):
        for key, button in self.buttons.items():
            button.setChecked(key == page)