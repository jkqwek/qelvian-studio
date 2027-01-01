from PySide6.QtCore import Qt, Signal, QRect, QPoint, QEvent, QTimer
from PySide6.QtWidgets import QWidget, QSizePolicy

from .designer_element import DesignerElement
from .canvas_painter import CanvasPainter


COMPONENT_DEFAULTS = {
    "Frame": ("frame", "Frame", 260, 160),
    "Container": ("container", "Container", 280, 180),
    "Button": ("button", "Button", 150, 42),
    "Card": ("card", "Card", 220, 130),
    "Label": ("label", "Label", 160, 32),
    "Text Input": ("input", "Enter text...", 220, 42),
    "Image": ("image", "Image", 180, 120),
    "Checkbox": ("checkbox", "Checkbox", 150, 32),
    "Switch": ("switch", "Switch", 120, 32),
    "Dropdown": ("dropdown", "Select an option", 190, 42),
    "Slider": ("slider", "Slider", 180, 36),
    "Table": ("table", "Table", 260, 150),
    "Icon": ("icon", "★", 48, 48),
}


class DesignerCanvas(CanvasPainter, QWidget):
    selection_changed = Signal(object)
    component_added = Signal(object)
    element_changed = Signal(object)
    hierarchy_changed = Signal()
    document_changed = Signal()
    zoom_changed = Signal(str)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        self.show_grid = True
        self.zoom = 1.0
        self.tool = "select"

        self.artboard_width = 760
        self.artboard_height = 460
        self.elements = []
        self.selected_element = None
        self.element_counters = {}

        self.scroll_area = None
        self.pan_active = False
        self.pan_start_position = QPoint()
        self.pan_start_horizontal = 0
        self.pan_start_vertical = 0

        self.setAcceptDrops(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.setMinimumSize(900, 600)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

    def set_scroll_area(self, scroll_area):
        self.scroll_area = scroll_area
        self._update_canvas_size()

    def artboard_origin(self):
        return QPoint(56, 56)

    def artboard_rect(self):
        origin = self.artboard_origin()

        return QRect(
            origin.x(),
            origin.y(),
            round(self.artboard_width * self.zoom),
            round(self.artboard_height * self.zoom),
        )

    def _update_canvas_size(self):
        origin = self.artboard_origin()

        required_width = (
            origin.x()
            + round(self.artboard_width * self.zoom)
            + 56
        )

        required_height = (
            origin.y()
            + round(self.artboard_height * self.zoom)
            + 56
        )

        self.setMinimumSize(
            max(900, required_width),
            max(600, required_height),
        )

        for element in self.elements:
            element.update_geometry()

        self.updateGeometry()
        self.update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update()

    def set_grid_visible(self, visible: bool):
        self.show_grid = visible
        self.update()

    def set_zoom(self, zoom_text: str):
        try:
            zoom_value = int(
                str(zoom_text).replace("%", "").strip()
            )
        except ValueError:
            zoom_value = 100

        zoom_value = max(25, min(200, zoom_value))
        new_zoom = zoom_value / 100

        if new_zoom == self.zoom:
            self.zoom_changed.emit(f"{zoom_value}%")
            return

        if self.scroll_area:
            anchor = self.scroll_area.viewport().rect().center()
        else:
            anchor = QPoint(self.width() // 2, self.height() // 2)

        self._zoom_at(new_zoom, anchor)

    def _zoom_at(self, new_zoom: float, viewport_position: QPoint):
        new_zoom = max(0.25, min(2.0, new_zoom))

        if new_zoom == self.zoom:
            self.zoom_changed.emit(f"{round(new_zoom * 100)}%")
            return

        if not self.scroll_area:
            self.zoom = new_zoom
            self._update_canvas_size()
            self.zoom_changed.emit(f"{round(new_zoom * 100)}%")
            return

        horizontal = self.scroll_area.horizontalScrollBar()
        vertical = self.scroll_area.verticalScrollBar()

        old_zoom = self.zoom
        origin = self.artboard_origin()

        old_content_x = horizontal.value() + viewport_position.x()
        old_content_y = vertical.value() + viewport_position.y()

        logical_x = (old_content_x - origin.x()) / old_zoom
        logical_y = (old_content_y - origin.y()) / old_zoom

        self.zoom = new_zoom
        self._update_canvas_size()

        new_content_x = origin.x() + logical_x * new_zoom
        new_content_y = origin.y() + logical_y * new_zoom

        target_horizontal = round(
            new_content_x - viewport_position.x()
        )
        target_vertical = round(
            new_content_y - viewport_position.y()
        )

        def restore_scroll_position():
            horizontal.setValue(target_horizontal)
            vertical.setValue(target_vertical)

        QTimer.singleShot(0, restore_scroll_position)

        self.zoom_changed.emit(f"{round(new_zoom * 100)}%")

    def _handle_zoom_wheel(self, event):
        if not event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            return False

        delta = event.angleDelta().y()

        if delta == 0:
            event.accept()
            return True

        current = round(self.zoom * 100)
        step = 10

        if delta > 0:
            target = min(200, current + step)
        else:
            target = max(25, current - step)

        if target != current:
            global_position = event.globalPosition().toPoint()

            if self.scroll_area:
                viewport_position = (
                    self.scroll_area.viewport().mapFromGlobal(
                        global_position
                    )
                )
            else:
                viewport_position = self.mapFromGlobal(global_position)

            self._zoom_at(target / 100, viewport_position)

        event.accept()
        return True

    def wheelEvent(self, event):
        if self._handle_zoom_wheel(event):
            return

        super().wheelEvent(event)

    def eventFilter(self, watched, event):
        if (
            event.type() == QEvent.Type.Wheel
            and self._handle_zoom_wheel(event)
        ):
            return True

        return super().eventFilter(watched, event)

    def set_tool(self, tool: str):
        self.tool = tool

        if self.pan_active:
            self.end_pan()

        if tool == "hand":
            self.setCursor(Qt.CursorShape.OpenHandCursor)

            for element in self.elements:
                element.setCursor(Qt.CursorShape.OpenHandCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

            for element in self.elements:
                element.setCursor(Qt.CursorShape.PointingHandCursor)

    def start_pan(self, global_position: QPoint):
        if not self.scroll_area:
            return

        self.pan_active = True
        self.pan_start_position = global_position

        self.pan_start_horizontal = (
            self.scroll_area.horizontalScrollBar().value()
        )

        self.pan_start_vertical = (
            self.scroll_area.verticalScrollBar().value()
        )

        self.setCursor(Qt.CursorShape.ClosedHandCursor)

        for element in self.elements:
            element.setCursor(Qt.CursorShape.ClosedHandCursor)

    def update_pan(self, global_position: QPoint):
        if not self.pan_active or not self.scroll_area:
            return

        delta = global_position - self.pan_start_position

        self.scroll_area.horizontalScrollBar().setValue(
            self.pan_start_horizontal - delta.x()
        )

        self.scroll_area.verticalScrollBar().setValue(
            self.pan_start_vertical - delta.y()
        )

    def end_pan(self):
        if not self.pan_active:
            return

        self.pan_active = False

        if self.tool == "hand":
            self.setCursor(Qt.CursorShape.OpenHandCursor)

            for element in self.elements:
                element.setCursor(Qt.CursorShape.OpenHandCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

            for element in self.elements:
                element.setCursor(Qt.CursorShape.PointingHandCursor)

    def add_component(
        self,
        component_name: str,
        position: QPoint | None = None,
    ):
        defaults = COMPONENT_DEFAULTS.get(component_name)

        if not defaults:
            return None

        component_type, text, width, height = defaults

        self.element_counters[component_type] = (
            self.element_counters.get(component_type, 0) + 1
        )

        number = self.element_counters[component_type]
        element_id = f"{component_type}_{number}"
        name = element_id

        if position is None:
            x = 30 + ((number - 1) % 5) * 24
            y = 30 + ((number - 1) % 5) * 24
        else:
            origin = self.artboard_origin()

            x = round(
                (position.x() - origin.x()) / self.zoom - width / 2
            )

            y = round(
                (position.y() - origin.y()) / self.zoom - height / 2
            )

            x = max(0, min(self.artboard_width - width, x))
            y = max(0, min(self.artboard_height - height, y))

        element = DesignerElement(
            self,
            element_id,
            component_type,
            name,
            text,
            x,
            y,
            width,
            height,
        )

        element.installEventFilter(self)

        self.elements.append(element)
        element.show()

        if self.tool == "hand":
            element.setCursor(Qt.CursorShape.OpenHandCursor)

        self.select_element(element)
        self.component_added.emit(element)
        self.hierarchy_changed.emit()
        self.document_changed.emit()

        return element

    def select_element(self, element):
        if element not in self.elements:
            element = None

        if self.selected_element is element:
            return

        if self.selected_element:
            self.selected_element.set_selected(False)

        self.selected_element = element

        if self.selected_element:
            self.selected_element.set_selected(True)

        self.selection_changed.emit(element)

    def select_element_by_id(self, element_id: str):
        for element in self.elements:
            if element.element_id == element_id:
                self.select_element(element)
                return

        self.select_element(None)

    def delete_selected(self):
        if not self.selected_element:
            return

        element = self.selected_element
        self.elements.remove(element)
        self.selected_element = None
        element.deleteLater()

        self.selection_changed.emit(None)
        self.hierarchy_changed.emit()
        self.document_changed.emit()

    def get_element(self, element_id: str):
        for element in self.elements:
            if element.element_id == element_id:
                return element

        return None

    def serialize(self) -> list:
        return [
            element.get_properties()
            for element in self.elements
        ]

    def load_state(self, state: list):
        for element in self.elements:
            element.deleteLater()

        self.elements.clear()
        self.selected_element = None
        self.element_counters.clear()

        for item in state:
            component_type = item.get("type", "button")
            element_id = item.get("id", component_type)

            try:
                number = int(element_id.rsplit("_", 1)[-1])

                self.element_counters[component_type] = max(
                    self.element_counters.get(component_type, 0),
                    number,
                )
            except ValueError:
                pass

            element = DesignerElement(
                self,
                element_id,
                component_type,
                item.get("name", element_id),
                item.get("text", ""),
                int(item.get("x", 20)),
                int(item.get("y", 20)),
                int(item.get("width", 150)),
                int(item.get("height", 42)),
                properties=item,
            )

            element.installEventFilter(self)

            if self.tool == "hand":
                element.setCursor(Qt.CursorShape.OpenHandCursor)

            self.elements.append(element)
            element.show()

        self.selection_changed.emit(None)
        self.hierarchy_changed.emit()
        self.update()

    def dragEnterEvent(self, event):
        if (
            event.mimeData().hasText()
            and event.mimeData().text() in COMPONENT_DEFAULTS
        ):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if self.artboard_rect().contains(event.position().toPoint()):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        position = event.position().toPoint()

        if not self.artboard_rect().contains(position):
            event.ignore()
            return

        self.add_component(event.mimeData().text(), position)
        event.acceptProposedAction()

    def keyPressEvent(self, event):
        if event.key() in (
            Qt.Key.Key_Delete,
            Qt.Key.Key_Backspace,
        ):
            self.delete_selected()
            event.accept()
            return

        super().keyPressEvent(event)

    def mousePressEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)
            return

        if self.tool == "hand":
            self.start_pan(event.globalPosition().toPoint())
            event.accept()
            return

        position = event.position().toPoint()

        if not self.artboard_rect().contains(position):
            self.select_element(None)
            return

        tool_components = {
            "frame": "Frame",
            "rect": "Card",
            "text": "Label",
        }

        if self.tool in tool_components:
            self.add_component(tool_components[self.tool], position)
            return

        if self.tool in ("select", "move"):
            self.select_element(None)

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.tool == "hand" and self.pan_active:
            self.update_pan(event.globalPosition().toPoint())
            event.accept()
            return

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if (
            event.button() == Qt.MouseButton.LeftButton
            and self.pan_active
        ):
            self.end_pan()
            event.accept()
            return

        super().mouseReleaseEvent(event)