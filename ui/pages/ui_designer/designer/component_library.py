from PySide6.QtCore import Qt, Signal, QMimeData, QPoint, QSize
from PySide6.QtGui import QDrag
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QWidget,
    QScrollArea,
)

from .designer_icons import create_icon


COMPONENTS = [
    ("Frame", "frame"),
    ("Container", "container"),
    ("Button", "button"),
    ("Card", "card"),
    ("Label", "label"),
    ("Text Input", "input"),
    ("Image", "image"),
    ("Checkbox", "checkbox"),
    ("Switch", "switch"),
    ("Dropdown", "dropdown"),
    ("Slider", "slider"),
    ("Table", "table"),
    ("Icon", "icon"),
]


class ComponentButton(QPushButton):
    def __init__(self, name: str, icon: str, parent=None):
        super().__init__(name, parent)

        self.component_name = name
        self.drag_start = QPoint()

        self.setIcon(create_icon(icon))
        self.setIconSize(QSize(19, 19))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(38)
        self.setProperty("class", "ComponentChip")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_start = event.position().toPoint()

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if not event.buttons() & Qt.MouseButton.LeftButton:
            return

        if (
            event.position().toPoint() - self.drag_start
        ).manhattanLength() < 8:
            return

        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setText(self.component_name)
        drag.setMimeData(mime_data)
        drag.exec(Qt.DropAction.CopyAction)


class ComponentLibrary(QFrame):
    component_requested = Signal(str)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("ComponentLibrary")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        title = QLabel("Components")
        title.setObjectName("PanelTitle")
        layout.addWidget(title)

        subtitle = QLabel("Drag elements onto the canvas")
        subtitle.setObjectName("PanelSubtitle")
        layout.addWidget(subtitle)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        content = QWidget()
        grid = QGridLayout(content)
        grid.setContentsMargins(0, 4, 0, 4)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(8)

        for index, (name, icon) in enumerate(COMPONENTS):
            button = ComponentButton(name, icon)
            button.clicked.connect(
                lambda checked=False, component=name:
                self.component_requested.emit(component)
            )

            grid.addWidget(button, index // 2, index % 2)

        scroll.setWidget(content)
        layout.addWidget(scroll)