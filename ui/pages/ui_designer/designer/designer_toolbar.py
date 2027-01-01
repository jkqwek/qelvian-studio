from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QWidget,
)

from .designer_icons import create_icon


class DesignerToolbar(QFrame):
    tool_selected = Signal(str)
    zoom_changed = Signal(str)
    grid_toggled = Signal(bool)
    undo_clicked = Signal()
    redo_clicked = Signal()
    preview_clicked = Signal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        self.setObjectName("DesignerToolbar")
        self.setFixedHeight(48)

        self._build_ui()

    def _build_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 6, 16, 6)
        layout.setSpacing(8)

        title = QLabel("UI Designer")
        title.setObjectName("ToolbarTitle")
        layout.addWidget(title)

        layout.addStretch()

        tools = [
            ("select", "select", "Select"),
            ("hand", "hand", "Pan"),
            ("frame", "frame", "Frame"),
            ("rect", "shape", "Shape"),
            ("text", "text", "Text"),
            ("components", "components", "Components"),
        ]

        self.tool_buttons = {}

        for tool_id, icon_name, tooltip in tools:
            button = QPushButton()
            button.setIcon(create_icon(icon_name))
            button.setIconSize(QSize(20, 20))
            button.setCheckable(True)
            button.setFixedSize(34, 30)
            button.setToolTip(tooltip)
            button.setProperty("class", "ToolIconButton")

            if tool_id == "select":
                button.setChecked(True)

            button.clicked.connect(
                lambda checked=False, selected_tool=tool_id:
                self._select_tool(selected_tool)
            )

            layout.addWidget(button)
            self.tool_buttons[tool_id] = button

        self.zoom_container = QFrame()
        self.zoom_container.setObjectName("ZoomContainer")
        self.zoom_container.setFixedSize(110, 30)

        zoom_layout = QHBoxLayout(self.zoom_container)
        zoom_layout.setContentsMargins(7, 0, 5, 0)
        zoom_layout.setSpacing(5)

        zoom_icon = QLabel()
        zoom_icon.setPixmap(
            create_icon("zoom").pixmap(QSize(17, 17))
        )
        zoom_icon.setFixedSize(17, 17)
        zoom_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)

        zoom_layout.addWidget(zoom_icon)

        self.zoom_combo = QComboBox()
        self.zoom_combo.setObjectName("ZoomCombo")
        self.zoom_combo.setEditable(True)
        self.zoom_combo.addItems(
            [
                "25%",
                "50%",
                "75%",
                "100%",
                "125%",
                "150%",
                "175%",
                "200%",
            ]
        )
        self.zoom_combo.setCurrentText("100%")
        self.zoom_combo.setFixedHeight(28)
        self.zoom_combo.setMinimumWidth(75)
        self.zoom_combo.setToolTip(
            "Canvas zoom. Enter a value from 25% to 200%."
        )

        self.zoom_combo.currentTextChanged.connect(
            self._on_zoom_changed
        )

        self.zoom_combo.lineEdit().returnPressed.connect(
            self._submit_zoom
        )

        zoom_layout.addWidget(self.zoom_combo)

        layout.addWidget(self.zoom_container)

        self.grid_btn = QPushButton()
        self.grid_btn.setIcon(create_icon("grid"))
        self.grid_btn.setIconSize(QSize(20, 20))
        self.grid_btn.setCheckable(True)
        self.grid_btn.setChecked(True)
        self.grid_btn.setFixedSize(34, 30)
        self.grid_btn.setToolTip("Toggle grid")
        self.grid_btn.setProperty("class", "ToolIconButton")
        self.grid_btn.toggled.connect(self.grid_toggled.emit)

        layout.addWidget(self.grid_btn)

        layout.addStretch()

        undo_btn = QPushButton("Undo")
        undo_btn.setIcon(create_icon("undo"))
        undo_btn.setIconSize(QSize(18, 18))
        undo_btn.setProperty("class", "SecondaryButton")
        undo_btn.clicked.connect(self.undo_clicked.emit)

        layout.addWidget(undo_btn)

        redo_btn = QPushButton("Redo")
        redo_btn.setIcon(create_icon("redo"))
        redo_btn.setIconSize(QSize(18, 18))
        redo_btn.setProperty("class", "SecondaryButton")
        redo_btn.clicked.connect(self.redo_clicked.emit)

        layout.addWidget(redo_btn)

        preview_btn = QPushButton("Preview")
        preview_btn.setIcon(create_icon("preview", "#0D1520"))
        preview_btn.setIconSize(QSize(18, 18))
        preview_btn.setProperty("class", "PrimaryButton")
        preview_btn.setStyleSheet("""
            QPushButton {
                background-color: #48B8F5;
                border: none;
                border-radius: 6px;
                color: #0D1520;
                font-weight: 700;
                padding: 5px 14px;
            }
            QPushButton:hover {
                background-color: #69C7FA;
            }
            QPushButton:pressed {
                background-color: #319DD8;
            }
        """)

        preview_btn.clicked.connect(self.preview_clicked.emit)
        layout.addWidget(preview_btn)

    def _on_zoom_changed(self, zoom_text: str):
        if zoom_text.strip():
            self.zoom_changed.emit(zoom_text)

    def _submit_zoom(self):
        self.zoom_changed.emit(
            self.zoom_combo.currentText()
        )

    def set_zoom_text(self, zoom_text: str):
        self.zoom_combo.blockSignals(True)
        self.zoom_combo.setCurrentText(zoom_text)
        self.zoom_combo.blockSignals(False)

    def _select_tool(self, active_id: str):
        for tool_id, button in self.tool_buttons.items():
            button.setChecked(tool_id == active_id)

        self.tool_selected.emit(active_id)