from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QComboBox,
    QScrollArea,
    QWidget,
)


class PropertiesPanel(QFrame):
    properties_changed = Signal(dict)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("PropertiesPanel")
        self.setFixedWidth(280)

        self.selected_element = None
        self._build_ui()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(16, 14, 16, 16)
        layout.setSpacing(10)

        title = QLabel("Properties")
        title.setObjectName("PanelTitle")
        layout.addWidget(title)

        self.name_input = QLineEdit()
        self.text_input = QLineEdit()

        layout.addLayout(self._labeled_row("Name", self.name_input))
        layout.addLayout(self._labeled_row("Text", self.text_input))

        layout.addWidget(self._section_header("Layout"))

        self.x_input = QLineEdit()
        self.y_input = QLineEdit()
        self.width_input = QLineEdit()
        self.height_input = QLineEdit()

        row_xy = QHBoxLayout()
        row_xy.addLayout(self._inline_field("X", self.x_input))
        row_xy.addLayout(self._inline_field("Y", self.y_input))
        layout.addLayout(row_xy)

        row_wh = QHBoxLayout()
        row_wh.addLayout(self._inline_field("W", self.width_input))
        row_wh.addLayout(self._inline_field("H", self.height_input))
        layout.addLayout(row_wh)

        layout.addWidget(self._section_header("Typography"))

        self.font_box = QComboBox()
        self.font_box.addItems(["Inter", "Segoe UI", "Arial", "Roboto"])
        layout.addWidget(self.font_box)

        self.font_size_input = QLineEdit()
        layout.addLayout(
            self._labeled_row("Size", self.font_size_input)
        )

        self.text_color_input = QLineEdit()
        layout.addLayout(
            self._labeled_row("Text color", self.text_color_input)
        )

        layout.addWidget(self._section_header("Fill"))

        self.fill_color_input = QLineEdit()
        layout.addLayout(
            self._labeled_row("Fill color", self.fill_color_input)
        )

        self.border_color_input = QLineEdit()
        layout.addLayout(
            self._labeled_row("Border", self.border_color_input)
        )

        layout.addWidget(self._section_header("Corner Radius"))

        self.radius_input = QLineEdit()
        layout.addWidget(self.radius_input)

        layout.addStretch()

        scroll.setWidget(container)
        outer.addWidget(scroll)

        self.editors = [
            self.name_input,
            self.text_input,
            self.x_input,
            self.y_input,
            self.width_input,
            self.height_input,
            self.font_size_input,
            self.text_color_input,
            self.fill_color_input,
            self.border_color_input,
            self.radius_input,
        ]

        for editor in self.editors:
            editor.editingFinished.connect(self._emit_changes)

        self.font_box.currentTextChanged.connect(self._emit_changes)

        self.set_enabled(False)

    def _section_header(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("SectionHeader")
        return label

    def _labeled_row(self, label: str, widget: QWidget) -> QHBoxLayout:
        row = QHBoxLayout()

        label_widget = QLabel(label)
        label_widget.setFixedWidth(75)
        label_widget.setObjectName("PropLabel")

        row.addWidget(label_widget)
        row.addWidget(widget)

        return row

    def _inline_field(self, label: str, widget: QWidget) -> QHBoxLayout:
        row = QHBoxLayout()

        label_widget = QLabel(label)
        label_widget.setObjectName("PropLabel")

        row.addWidget(label_widget)
        row.addWidget(widget)

        return row

    def set_enabled(self, enabled: bool):
        for editor in self.editors:
            editor.setEnabled(enabled)

        self.font_box.setEnabled(enabled)

    def set_element(self, element):
        self.selected_element = element

        if element is None:
            self.set_enabled(False)
            for editor in self.editors:
                editor.clear()
            return

        self.set_enabled(True)

        properties = element.get_properties()

        values = {
            self.name_input: properties["name"],
            self.text_input: properties["text"],
            self.x_input: properties["x"],
            self.y_input: properties["y"],
            self.width_input: properties["width"],
            self.height_input: properties["height"],
            self.font_size_input: properties["font_size"],
            self.text_color_input: properties["text_color"],
            self.fill_color_input: properties["fill_color"],
            self.border_color_input: properties["border_color"],
            self.radius_input: properties["corner_radius"],
        }

        for editor, value in values.items():
            editor.blockSignals(True)
            editor.setText(str(value))
            editor.blockSignals(False)

        self.font_box.blockSignals(True)
        self.font_box.setCurrentText(properties["font_family"])
        self.font_box.blockSignals(False)

    def set_selected_name(self, name: str):
        self.name_input.setText(name)

    def _emit_changes(self):
        if not self.selected_element:
            return

        properties = {
            "name": self.name_input.text().strip(),
            "text": self.text_input.text(),
            "font_family": self.font_box.currentText(),
            "fill_color": self.fill_color_input.text().strip(),
            "text_color": self.text_color_input.text().strip(),
            "border_color": self.border_color_input.text().strip(),
        }

        numeric_fields = {
            "x": self.x_input,
            "y": self.y_input,
            "width": self.width_input,
            "height": self.height_input,
            "font_size": self.font_size_input,
            "corner_radius": self.radius_input,
        }

        for key, editor in numeric_fields.items():
            try:
                properties[key] = int(editor.text())
            except ValueError:
                editor.setText(str(self.selected_element.get_properties()[key]))
                properties[key] = self.selected_element.get_properties()[key]

        self.properties_changed.emit(properties)