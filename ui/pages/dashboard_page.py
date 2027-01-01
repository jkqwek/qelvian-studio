from pathlib import Path
import math
import time

from PySide6.QtCore import Qt, Signal, QTimer, QPointF, QRectF
from PySide6.QtGui import (
    QPixmap,
    QPainter,
    QColor,
    QPainterPath,
    QRadialGradient,
    QPen,
)
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QFrame,
    QSizePolicy,
)

from ui.styles.colors import Colors
from ui.components.icons import get_icon


PROJECT_ROOT = Path(__file__).resolve().parents[2]
IMAGES_DIR = PROJECT_ROOT / "assets" / "images"


def load_image(filename):
    """Load an image from the assets directory."""
    path = IMAGES_DIR / filename
    pixmap = QPixmap(str(path))

    if pixmap.isNull():
        print(f"[Qelvian] Image not found: {path}")

    return pixmap


class AnimatedCube(QWidget):
    """Floating cube with a subtle horizontal shadow."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground,
            True
        )

        self.setFixedSize(270, 230)

        self.pixmap = load_image("hero-cube.png")

        if self.pixmap.isNull():
            self.pixmap = get_icon(
                "component",
                Colors.ACCENT_LIGHT
            ).pixmap(140, 140)

        self.started_at = time.monotonic()

        self.timer = QTimer(self)
        self.timer.setInterval(16)
        self.timer.timeout.connect(self.update)
        self.timer.start()

    def paintEvent(self, event):
        if self.pixmap.isNull():
            return

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )
        painter.setRenderHint(
            QPainter.RenderHint.SmoothPixmapTransform
        )

        elapsed = time.monotonic() - self.started_at

        float_offset = math.sin(elapsed * 1.3) * 8
        tilt = math.sin(elapsed * 0.8) * 3

        center_x = self.width() / 2
        center_y = self.height() / 2 + float_offset

        # Soft shadow
        shadow_y = 207

        shadow = QRadialGradient(
            QPointF(center_x, shadow_y),
            75
        )

        shadow.setColorAt(0.0, QColor(0, 0, 0, 22))
        shadow.setColorAt(0.4, QColor(0, 0, 0, 9))
        shadow.setColorAt(1.0, QColor(0, 0, 0, 0))

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(shadow)

        painter.drawEllipse(
            QRectF(
                center_x - 75,
                shadow_y - 5,
                150,
                10
            )
        )

        # Cube
        scaled_pixmap = self.pixmap.scaled(
            205,
            195,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        painter.save()

        painter.translate(center_x, center_y)
        painter.rotate(tilt)

        painter.drawPixmap(
            QPointF(
                -scaled_pixmap.width() / 2,
                -scaled_pixmap.height() / 2
            ),
            scaled_pixmap
        )

        painter.restore()
        painter.end()


class BackgroundFrame(QFrame):
    """Rounded panel with a full-cover background image and overlay."""

    def __init__(self, image_name, overlay_alpha=85, parent=None):
        super().__init__(parent)

        self.background_pixmap = load_image(image_name)
        self.overlay_alpha = overlay_alpha

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground,
            True
        )

        self.setAutoFillBackground(False)

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )
        painter.setRenderHint(
            QPainter.RenderHint.SmoothPixmapTransform
        )

        rect = self.rect().adjusted(0, 0, -1, -1)

        path = QPainterPath()
        path.addRoundedRect(rect, 20, 20)

        painter.setClipPath(path)

        # Background image
        if not self.background_pixmap.isNull() and not rect.isEmpty():
            scaled_pixmap = self.background_pixmap.scaled(
                rect.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )

            x = rect.x() + (rect.width() - scaled_pixmap.width()) // 2
            y = rect.y() + (rect.height() - scaled_pixmap.height()) // 2

            painter.drawPixmap(
                int(x),
                int(y),
                scaled_pixmap
            )

        # Dark overlay
        painter.fillPath(
            path,
            QColor(8, 18, 30, self.overlay_alpha)
        )

        painter.end()


class ClickableCard(QFrame):
    """Clickable card with a full-size background image."""

    clicked = Signal()

    def __init__(self, image_name="tool-card-background.png", parent=None):
        super().__init__(parent)

        self.setObjectName("ToolCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)

        self.background_pixmap = load_image(image_name)
        self.hovered = False

    def enterEvent(self, event):
        self.hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.hovered = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )
        painter.setRenderHint(
            QPainter.RenderHint.SmoothPixmapTransform
        )

        # Full card area
        rect = self.rect()

        path = QPainterPath()
        path.addRoundedRect(
            QRectF(rect),
            16,
            16
        )

        painter.setClipPath(path)

        # Base background
        painter.fillPath(
            path,
            QColor(Colors.SURFACE)
        )

        # Full-size background image
        if not self.background_pixmap.isNull():
            painter.drawPixmap(
                rect,
                self.background_pixmap,
                self.background_pixmap.rect()
            )

        # Dark overlay
        painter.fillPath(
            path,
            QColor(10, 22, 36, 155)
        )

        # Hover border
        border_color = (
            QColor(Colors.ACCENT)
            if self.hovered
            else QColor(Colors.BORDER)
        )

        painter.setClipping(False)
        painter.setPen(QPen(border_color, 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)

        painter.drawPath(path)

        painter.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

        super().mousePressEvent(event)


class DashboardPage(QWidget):
    new_project_clicked = Signal()
    open_project_clicked = Signal()
    page_requested = Signal(str)

    def __init__(self):
        super().__init__()

        self.setObjectName("DashboardPage")
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"""
            QWidget#DashboardPage {{
                background-color: {Colors.BACKGROUND};
                border: none;
            }}

            QWidget#DashboardPage QLabel {{
                background: transparent;
                border: none;
                padding: 0;
            }}
        """)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(26, 22, 26, 24)
        self.main_layout.setSpacing(18)

        self.main_layout.addWidget(self.create_hero())
        self.main_layout.addLayout(self.create_statistics_section())
        self.main_layout.addLayout(self.create_tools_section())
        self.main_layout.addLayout(self.create_recent_section())

        self.main_layout.addStretch(1)

    def create_hero(self):
        card = BackgroundFrame(
            "hero-background.png",
            overlay_alpha=85
        )

        card.setObjectName("HeroCard")
        card.setMinimumHeight(275)

        card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        card.setStyleSheet("""
            QFrame#HeroCard {
                background: transparent;
                border: none;
                border-radius: 20px;
            }

            QFrame#HeroCard QLabel {
                background: transparent;
                border: none;
            }
        """)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(32, 24, 28, 24)
        layout.setSpacing(12)

        content = QVBoxLayout()
        content.setSpacing(12)

        eyebrow = QLabel("YOUR CREATIVE WORKSPACE")
        eyebrow.setStyleSheet(f"""
            color: {Colors.ACCENT_LIGHT};
            font-size: 13px;
            font-weight: 750;
            letter-spacing: 1.6px;
        """)

        title = QLabel(
            f'From idea to <span style="color: {Colors.ACCENT};">application.</span>'
        )
        title.setTextFormat(Qt.TextFormat.RichText)
        title.setStyleSheet(f"""
            color: {Colors.TEXT};
            font-size: 39px;
            font-weight: 750;
        """)

        description = QLabel(
            "Design interfaces, connect data and create applications "
            "without writing every line manually."
        )
        description.setWordWrap(True)
        description.setMaximumWidth(510)
        description.setStyleSheet(f"""
            color: {Colors.TEXT_SECONDARY};
            font-size: 16px;
        """)

        buttons = QHBoxLayout()
        buttons.setSpacing(12)

        create_button = QPushButton("＋  Create project")
        create_button.setCursor(Qt.CursorShape.PointingHandCursor)
        create_button.setMinimumHeight(48)

        create_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {Colors.ACCENT};
                color: #071522;
                border: none;
                border-radius: 11px;
                padding: 0 19px;
                font-size: 14px;
                font-weight: 700;
            }}

            QPushButton:hover {{
                background-color: {Colors.ACCENT_HOVER};
            }}

            QPushButton:pressed {{
                background-color: #3199D5;
            }}
        """)

        create_button.clicked.connect(
            self.new_project_clicked.emit
        )

        open_button = QPushButton("  Open project")
        open_button.setIcon(get_icon("folder", Colors.TEXT))
        open_button.setCursor(Qt.CursorShape.PointingHandCursor)
        open_button.setMinimumHeight(48)

        open_button.setStyleSheet(f"""
            QPushButton {{
                background-color: rgba(18, 34, 50, 210);
                color: {Colors.TEXT};
                border: 1px solid {Colors.BORDER};
                border-radius: 11px;
                padding: 0 17px;
                font-size: 14px;
                font-weight: 600;
            }}

            QPushButton:hover {{
                background-color: {Colors.SURFACE_HOVER};
                border-color: {Colors.ACCENT};
            }}
        """)

        open_button.clicked.connect(
            self.open_project_clicked.emit
        )

        buttons.addWidget(create_button)
        buttons.addWidget(open_button)
        buttons.addStretch()

        content.addWidget(eyebrow)
        content.addWidget(title)
        content.addWidget(description)
        content.addSpacing(5)
        content.addLayout(buttons)
        content.addStretch()

        layout.addLayout(content, 1)

        cube = AnimatedCube()

        layout.addWidget(
            cube,
            0,
            Qt.AlignmentFlag.AlignVCenter
        )

        return card

    # ---------------------------------------------------------
    # STATISTICS
    # ---------------------------------------------------------

    def create_statistics_section(self):
        layout = QGridLayout()
        layout.setSpacing(15)

        layout.addWidget(
            self.create_stat(
                "PROJECTS",
                "0",
                "Your saved projects",
                "folder"
            ),
            0, 0
        )

        layout.addWidget(
            self.create_stat(
                "COMPONENTS",
                "0",
                "UI elements created",
                "component"
            ),
            0, 1
        )

        layout.addWidget(
            self.create_stat(
                "BUILDS",
                "0",
                "Applications generated",
                "code"
            ),
            0, 2
        )

        for column in range(3):
            layout.setColumnStretch(column, 1)

        return layout

    def create_stat(self, title, value, description, icon_name):
        card = QFrame()
        card.setObjectName("StatCard")
        card.setMinimumHeight(118)

        card.setStyleSheet(f"""
            QFrame#StatCard {{
                background-color: {Colors.SURFACE};
                border: 1px solid {Colors.BORDER};
                border-radius: 16px;
            }}

            QFrame#StatCard QLabel {{
                background: transparent;
                border: none;
            }}
        """)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(18, 15, 18, 15)
        layout.setSpacing(15)

        icon_container = QFrame()
        icon_container.setFixedSize(64, 64)

        icon_container.setStyleSheet(f"""
            QFrame {{
                background-color: #193B55;
                border: none;
                border-radius: 17px;
            }}
        """)

        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon = QLabel()
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setPixmap(
            get_icon(
                icon_name,
                Colors.ACCENT_LIGHT
            ).pixmap(33, 33)
        )

        icon_layout.addWidget(icon)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        name = QLabel(title)
        name.setStyleSheet(f"""
            color: {Colors.TEXT_SECONDARY};
            font-size: 12px;
            font-weight: 750;
            letter-spacing: 1px;
        """)

        number = QLabel(value)
        number.setStyleSheet(f"""
            color: {Colors.TEXT};
            font-size: 30px;
            font-weight: 750;
        """)

        hint = QLabel(description)
        hint.setStyleSheet(f"""
            color: {Colors.TEXT_MUTED};
            font-size: 13px;
        """)

        text_layout.addWidget(name)
        text_layout.addWidget(number)
        text_layout.addWidget(hint)

        arrow = QLabel()
        arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
        arrow.setFixedSize(38, 38)

        arrow.setPixmap(
            get_icon(
                "arrow",
                Colors.ACCENT_LIGHT
            ).pixmap(18, 18)
        )

        arrow.setStyleSheet("""
            background-color: #1B3045;
            border: none;
            border-radius: 19px;
        """)

        layout.addWidget(icon_container)
        layout.addLayout(text_layout, 1)
        layout.addWidget(
            arrow,
            0,
            Qt.AlignmentFlag.AlignVCenter
        )

        return card

    # ---------------------------------------------------------
    # START BUILDING
    # ---------------------------------------------------------

    def create_tools_section(self):
        section = QVBoxLayout()
        section.setSpacing(12)

        header = QHBoxLayout()

        title = QLabel("Start building")
        title.setStyleSheet(f"""
            color: {Colors.TEXT};
            font-size: 23px;
            font-weight: 750;
        """)

        explore = QLabel("Explore your workspace  →")
        explore.setStyleSheet(f"""
            color: {Colors.ACCENT};
            font-size: 14px;
            font-weight: 650;
        """)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(explore)

        section.addLayout(header)

        tools = QGridLayout()
        tools.setSpacing(15)

        tools.addWidget(
            self.create_tool(
                "designer",
                "Visual Designer",
                "Create interfaces using drag and drop.",
                "designer",
                "01"
            ),
            0, 0
        )

        tools.addWidget(
            self.create_tool(
                "database",
                "Database",
                "Manage application data and tables.",
                "database",
                "02"
            ),
            0, 1
        )

        tools.addWidget(
            self.create_tool(
                "logic",
                "Logic Designer",
                "Build application logic visually.",
                "logic",
                "03"
            ),
            0, 2
        )

        for column in range(3):
            tools.setColumnStretch(column, 1)

        section.addLayout(tools)

        return section

    def create_tool(self, icon_name, title, description, page, number):
        card = ClickableCard()
        card.setMinimumHeight(135)

        card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        card.setStyleSheet("""
            QFrame#ToolCard {
                background: transparent;
                border: none;
            }

            QFrame#ToolCard QLabel {
                background: transparent;
                border: none;
            }
        """)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(17, 15, 17, 15)
        layout.setSpacing(15)

        icon_container = QFrame()
        icon_container.setFixedSize(70, 70)

        icon_container.setStyleSheet("""
            QFrame {
                background-color: rgba(20, 65, 95, 205);
                border: none;
                border-radius: 18px;
            }
        """)

        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon = QLabel()
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setPixmap(
            get_icon(
                icon_name,
                Colors.ACCENT_LIGHT
            ).pixmap(37, 37)
        )

        icon_layout.addWidget(icon)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(6)

        name = QLabel(title)
        name.setStyleSheet(f"""
            color: {Colors.TEXT};
            font-size: 16px;
            font-weight: 750;
        """)

        description_label = QLabel(description)
        description_label.setWordWrap(True)
        description_label.setStyleSheet(f"""
            color: {Colors.TEXT_SECONDARY};
            font-size: 13px;
        """)

        text_layout.addStretch()
        text_layout.addWidget(name)
        text_layout.addWidget(description_label)
        text_layout.addStretch()

        right_layout = QVBoxLayout()
        right_layout.setSpacing(0)

        number_label = QLabel(number)
        number_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        number_label.setFixedSize(34, 25)

        number_label.setStyleSheet(f"""
            color: {Colors.ACCENT_LIGHT};
            background-color: rgba(22, 67, 96, 220);
            border: none;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 750;
        """)

        right_layout.addWidget(
            number_label,
            0,
            Qt.AlignmentFlag.AlignRight
        )

        right_layout.addStretch()

        arrow = QLabel()
        arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
        arrow.setFixedSize(34, 34)

        arrow.setPixmap(
            get_icon(
                "arrow",
                Colors.ACCENT_LIGHT
            ).pixmap(18, 18)
        )

        arrow.setStyleSheet("""
            background-color: rgba(22, 57, 82, 220);
            border: none;
            border-radius: 17px;
        """)

        right_layout.addWidget(
            arrow,
            0,
            Qt.AlignmentFlag.AlignRight
        )

        layout.addWidget(icon_container)
        layout.addLayout(text_layout, 1)
        layout.addLayout(right_layout)

        card.clicked.connect(
            lambda target=page: self.page_requested.emit(target)
        )

        return card

    # ---------------------------------------------------------
    # RECENT PROJECTS
    # ---------------------------------------------------------

    def create_recent_section(self):
        section = QVBoxLayout()
        section.setSpacing(12)

        header = QHBoxLayout()

        title = QLabel("Recent projects")
        title.setStyleSheet(f"""
            color: {Colors.TEXT};
            font-size: 23px;
            font-weight: 750;
        """)

        view_all = QLabel("View all  →")
        view_all.setStyleSheet(f"""
            color: {Colors.ACCENT};
            font-size: 14px;
            font-weight: 650;
        """)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(view_all)

        section.addLayout(header)

        empty_card = QFrame()
        empty_card.setObjectName("RecentProjectsCard")
        empty_card.setMinimumHeight(135)

        empty_card.setStyleSheet(f"""
            QFrame#RecentProjectsCard {{
                background-color: {Colors.SURFACE};
                border: 1px solid {Colors.BORDER};
                border-radius: 16px;
            }}

            QFrame#RecentProjectsCard QLabel {{
                background: transparent;
                border: none;
            }}
        """)

        layout = QHBoxLayout(empty_card)
        layout.setContentsMargins(24, 17, 24, 17)
        layout.setSpacing(20)

        folder_icon = QLabel()
        folder_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        folder_icon.setFixedSize(90, 75)

        folder_pixmap = load_image("recent-folder.png")

        if not folder_pixmap.isNull():
            folder_icon.setPixmap(
                folder_pixmap.scaled(
                    80,
                    70,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )
        else:
            folder_icon.setPixmap(
                get_icon(
                    "folder",
                    Colors.ACCENT
                ).pixmap(65, 65)
            )

        text_layout = QVBoxLayout()
        text_layout.setSpacing(5)

        empty_title = QLabel("No projects yet")
        empty_title.setStyleSheet(f"""
            color: {Colors.TEXT};
            font-size: 17px;
            font-weight: 750;
        """)

        empty_description = QLabel(
            "Create your first project to get started with Qelvian Studio."
        )
        empty_description.setWordWrap(True)
        empty_description.setStyleSheet(f"""
            color: {Colors.TEXT_SECONDARY};
            font-size: 14px;
        """)

        text_layout.addStretch()
        text_layout.addWidget(empty_title)
        text_layout.addWidget(empty_description)
        text_layout.addStretch()

        create_button = QPushButton("＋  Create project")
        create_button.setCursor(Qt.CursorShape.PointingHandCursor)
        create_button.setMinimumHeight(48)

        create_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {Colors.ACCENT};
                color: #071522;
                border: none;
                border-radius: 11px;
                padding: 0 18px;
                font-size: 14px;
                font-weight: 700;
            }}

            QPushButton:hover {{
                background-color: {Colors.ACCENT_HOVER};
            }}
        """)

        create_button.clicked.connect(
            self.new_project_clicked.emit
        )

        layout.addWidget(folder_icon)
        layout.addLayout(text_layout, 1)
        layout.addWidget(create_button)

        section.addWidget(empty_card)

        return section