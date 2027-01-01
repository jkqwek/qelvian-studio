from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QPainter, QColor, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QScrollArea,
    QDialog,
    QLabel,
    QPushButton,
    QFrame,
    QSizePolicy,
)

from .designer.designer_toolbar import DesignerToolbar
from .designer.component_library import ComponentLibrary
from .designer.hierarchy_panel import HierarchyPanel
from .designer.properties_panel import PropertiesPanel
from .designer.canvas import DesignerCanvas, DesignerElement


DESIGNER_QSS = """
#DesignerToolbar, #ComponentLibrary, #HierarchyPanel, #PropertiesPanel {
    background-color: #0b1523;
    border: 1px solid #16263b;
}
#ToolbarTitle {
    color: #f1f5f9;
    font-size: 15px;
    font-weight: 700;
}
#PanelTitle {
    color: #f8fafc;
    font-size: 14px;
    font-weight: 600;
}
#PanelSubtitle {
    color: #64748b;
    font-size: 11px;
}
#SectionHeader {
    color: #cbd5e1;
    font-size: 12px;
    font-weight: 600;
    margin-top: 6px;
}
#PropLabel {
    color: #94a3b8;
    font-size: 12px;
}
QPushButton[class="ComponentChip"] {
    background-color: #0f1c2e;
    border: 1px solid #1c304a;
    border-radius: 6px;
    color: #cbd5e1;
    font-size: 12px;
    text-align: left;
    padding-left: 8px;
}
QPushButton[class="ComponentChip"]:hover {
    background-color: #162840;
    border-color: #268bd2;
}
QPushButton[class="ToolIconButton"] {
    background-color: #0f1c2e;
    border: 1px solid #1c304a;
    border-radius: 6px;
    color: #cbd5e1;
}
QPushButton[class="ToolIconButton"]:checked {
    background-color: #0c4a6e;
    border-color: #38bdf8;
    color: #ffffff;
}
QPushButton[class="SecondaryButton"] {
    background-color: #0f1c2e;
    border: 1px solid #1c304a;
    border-radius: 6px;
    color: #cbd5e1;
    padding: 5px 12px;
}
QPushButton[class="PrimaryButton"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1688d4, stop:1 #0f6292);
    border: none;
    border-radius: 6px;
    color: #ffffff;
    font-weight: 600;
    padding: 5px 14px;
}
QLineEdit, QComboBox {
    background-color: #0f1c2e;
    border: 1px solid #1e324d;
    border-radius: 5px;
    color: #e2e8f0;
    padding: 5px 6px;
    font-size: 12px;
}
QLineEdit:disabled, QComboBox:disabled {
    color: #52677e;
    background-color: #0b1523;
}
QTreeWidget#HierarchyTree {
    background-color: transparent;
    border: none;
    color: #cbd5e1;
    font-size: 12px;
}
QTreeWidget#HierarchyTree::item {
    padding: 5px;
}
QTreeWidget#HierarchyTree::item:selected {
    background-color: #0c4a6e;
    border-radius: 4px;
    color: #ffffff;
}
QCheckBox {
    color: #cbd5e1;
    font-size: 11px;
}
QScrollArea {
    background-color: transparent;
    border: none;
}
QScrollBar:vertical {
    background: #0b1523;
    width: 7px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #29435d;
    border-radius: 3px;
    min-height: 25px;
}
QScrollBar::handle:vertical:hover {
    background: #48b8f5;
}
QScrollBar:horizontal {
    background: #0b1523;
    height: 7px;
    margin: 0;
}
QScrollBar::handle:horizontal {
    background: #29435d;
    border-radius: 3px;
    min-width: 25px;
}
QScrollBar::handle:horizontal:hover {
    background: #48b8f5;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
    height: 0;
}
"""


class PreviewSurface(QWidget):
    def __init__(self, state: list, parent=None):
        super().__init__(parent)

        self.zoom = 1.0
        self.setFixedSize(760, 460)

        self.elements = []

        for properties in state:
            element = DesignerElement(
                self,
                properties.get("id", "preview_element"),
                properties.get("type", "button"),
                properties.get("name", ""),
                properties.get("text", ""),
                int(properties.get("x", 0)),
                int(properties.get("y", 0)),
                int(properties.get("width", 150)),
                int(properties.get("height", 42)),
                properties=properties,
                interactive=False,
            )

            element.show()
            self.elements.append(element)

    def artboard_origin(self):
        return QPoint(0, 0)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#0d1828"))


class PreviewDialog(QDialog):
    def __init__(self, state: list, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Qelvian Studio — Preview")
        self.setMinimumSize(900, 650)
        self.resize(1000, 720)

        self.setStyleSheet("""
            QDialog {
                background-color: #08111c;
            }
            QLabel {
                color: #f1f5f9;
                font-size: 13px;
            }
            QPushButton {
                background-color: #0f1c2e;
                color: #e2e8f0;
                border: 1px solid #1c304a;
                border-radius: 6px;
                padding: 7px 16px;
            }
            QPushButton:hover {
                background-color: #162840;
                border-color: #268bd2;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(14)

        header = QHBoxLayout()

        title = QLabel("Preview")
        title.setStyleSheet(
            "font-size: 16px; font-weight: 700;"
        )

        close_button = QPushButton("Close")
        close_button.clicked.connect(self.close)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(close_button)

        layout.addLayout(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(False)
        scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.surface = PreviewSurface(state)
        scroll.setWidget(self.surface)

        layout.addWidget(scroll)


class UIDesignerPage(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        self.setStyleSheet(DESIGNER_QSS)

        self.history = []
        self.history_index = -1

        self._build_ui()
        self._connect_signals()
        self._setup_shortcuts()
        self._save_history()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.toolbar = DesignerToolbar()
        root.addWidget(self.toolbar)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        left_splitter = QSplitter(Qt.Orientation.Vertical)
        left_splitter.setFixedWidth(250)

        self.component_library = ComponentLibrary()
        self.hierarchy_panel = HierarchyPanel()

        left_splitter.addWidget(self.component_library)
        left_splitter.addWidget(self.hierarchy_panel)
        left_splitter.setSizes([340, 360])

        self.canvas = DesignerCanvas()
        self.canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self.canvas_scroll = QScrollArea()
        self.canvas_scroll.setWidgetResizable(True)
        self.canvas_scroll.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
        )
        self.canvas_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.canvas_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.canvas_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.canvas_scroll.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        self.canvas_scroll.setWidget(self.canvas)

        self.canvas.set_scroll_area(self.canvas_scroll)

        self.properties_panel = PropertiesPanel()

        body.addWidget(left_splitter)
        body.addWidget(self.canvas_scroll, 1)
        body.addWidget(self.properties_panel)

        root.addLayout(body, 1)

    def _connect_signals(self):
        self.component_library.component_requested.connect(
            self.canvas.add_component
        )

        self.toolbar.grid_toggled.connect(
            self.canvas.set_grid_visible
        )

        self.toolbar.zoom_changed.connect(
            self.set_zoom
        )

        self.canvas.zoom_changed.connect(
            self.toolbar.set_zoom_text
        )

        self.toolbar.tool_selected.connect(
            self.canvas.set_tool
        )

        self.toolbar.undo_clicked.connect(self.undo)
        self.toolbar.redo_clicked.connect(self.redo)
        self.toolbar.preview_clicked.connect(self.show_preview)

        self.canvas.selection_changed.connect(
            self.on_selection_changed
        )

        self.canvas.component_added.connect(
            self.update_hierarchy
        )

        self.canvas.hierarchy_changed.connect(
            self.update_hierarchy
        )

        self.canvas.document_changed.connect(
            self._save_history
        )

        self.canvas.element_changed.connect(
            self.on_element_changed
        )

        self.hierarchy_panel.item_selected.connect(
            self.canvas.select_element_by_id
        )

        self.properties_panel.properties_changed.connect(
            self.apply_properties
        )

    def _setup_shortcuts(self):
        shortcut_definitions = [
            (("Ctrl++", "Ctrl+=", "Ctrl+Shift+="), self.zoom_in),
            (("Ctrl+-",), self.zoom_out),
            (("Ctrl+0",), self.reset_zoom),
        ]

        self.zoom_shortcuts = []

        for sequences, callback in shortcut_definitions:
            for sequence in sequences:
                shortcut = QShortcut(
                    QKeySequence(sequence),
                    self,
                )

                shortcut.setContext(
                    Qt.ShortcutContext.WidgetWithChildrenShortcut
                )

                shortcut.activated.connect(callback)
                self.zoom_shortcuts.append(shortcut)

    def set_zoom(self, zoom_text: str):
        try:
            zoom_value = int(
                str(zoom_text).replace("%", "").strip()
            )
        except ValueError:
            zoom_value = 100

        zoom_value = max(25, min(200, zoom_value))
        normalized_text = f"{zoom_value}%"

        self.canvas.set_zoom(normalized_text)
        self.toolbar.set_zoom_text(normalized_text)

    def zoom_in(self):
        current_zoom = round(self.canvas.zoom * 100)
        self.set_zoom(f"{current_zoom + 10}%")

    def zoom_out(self):
        current_zoom = round(self.canvas.zoom * 100)
        self.set_zoom(f"{current_zoom - 10}%")

    def reset_zoom(self):
        self.set_zoom("100%")

    def on_selection_changed(self, element):
        self.properties_panel.set_element(element)
        self.hierarchy_panel.select_element(element)

    def update_hierarchy(self, *args):
        self.hierarchy_panel.set_elements(
            self.canvas.elements
        )

        if self.canvas.selected_element:
            self.hierarchy_panel.select_element(
                self.canvas.selected_element
            )

    def on_element_changed(self, element):
        if element is self.canvas.selected_element:
            self.properties_panel.set_element(element)

    def apply_properties(self, properties: dict):
        element = self.canvas.selected_element

        if not element:
            return

        element.apply_properties(properties)

        self.update_hierarchy()
        self.properties_panel.set_element(element)

    def _save_history(self):
        state = self.canvas.serialize()

        if self.history_index >= 0:
            current_state = self.history[self.history_index]

            if state == current_state:
                return

        self.history = self.history[:self.history_index + 1]
        self.history.append(state)
        self.history_index = len(self.history) - 1

    def undo(self):
        if self.history_index <= 0:
            return

        self.history_index -= 1

        self.canvas.load_state(
            self.history[self.history_index]
        )

        self.update_hierarchy()

    def redo(self):
        if self.history_index >= len(self.history) - 1:
            return

        self.history_index += 1

        self.canvas.load_state(
            self.history[self.history_index]
        )

        self.update_hierarchy()

    def show_preview(self):
        dialog = PreviewDialog(
            self.canvas.serialize(),
            self,
        )

        dialog.exec()


DesignerPage = UIDesignerPage