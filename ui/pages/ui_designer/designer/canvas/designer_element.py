from PySide6.QtCore import Qt, Signal, QRect, QPoint
from PySide6.QtGui import QPainter, QPen, QColor, QFont
from PySide6.QtWidgets import QWidget


class DesignerElement(QWidget):
    def __init__(
        self,
        canvas,
        element_id: str,
        component_type: str,
        name: str,
        text: str,
        x: int,
        y: int,
        width: int,
        height: int,
        properties: dict | None = None,
        interactive: bool = True,
    ):
        super().__init__(canvas)

        self.canvas = canvas
        self.element_id = element_id
        self.component_type = component_type
        self.element_name = name
        self.text = text

        self.x = x
        self.y = y
        self.element_width = width
        self.element_height = height

        self.fill_color = "#1688d4"
        self.text_color = "#FFFFFF"
        self.border_color = "#38bdf8"
        self.font_family = "Inter"
        self.font_size = 14
        self.corner_radius = 8
        self.interactive = interactive

        self.selected_state = False
        self.dragging = False
        self.resizing = False
        self.drag_global_position = QPoint()
        self.drag_start_x = self.x
        self.drag_start_y = self.y
        self.drag_start_width = self.element_width
        self.drag_start_height = self.element_height

        if properties:
            self.apply_properties(properties, notify=False)

        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.update_geometry()

    def update_geometry(self):
        zoom = self.canvas.zoom
        origin = self.canvas.artboard_origin()

        self.setGeometry(
            origin.x() + round(self.x * zoom),
            origin.y() + round(self.y * zoom),
            max(1, round(self.element_width * zoom)),
            max(1, round(self.element_height * zoom)),
        )
        self.update()

    def set_selected(self, selected: bool):
        self.selected_state = selected
        self.update()

    def apply_properties(self, properties: dict, notify: bool = True):
        if "name" in properties:
            self.element_name = str(properties["name"])

        if "text" in properties:
            self.text = str(properties["text"])

        for key, attribute in (
            ("x", "x"),
            ("y", "y"),
            ("width", "element_width"),
            ("height", "element_height"),
            ("font_size", "font_size"),
            ("corner_radius", "corner_radius"),
        ):
            if key in properties:
                try:
                    value = int(properties[key])
                    if key in ("width", "height", "font_size"):
                        value = max(1, value)
                    if key == "corner_radius":
                        value = max(0, value)
                    setattr(self, attribute, value)
                except (TypeError, ValueError):
                    pass

        for key, attribute in (
            ("fill_color", "fill_color"),
            ("text_color", "text_color"),
            ("border_color", "border_color"),
            ("font_family", "font_family"),
        ):
            if key in properties:
                setattr(self, attribute, str(properties[key]))

        self.update_geometry()

        if notify:
            self.canvas.document_changed.emit()
            self.canvas.hierarchy_changed.emit()

    def get_properties(self) -> dict:
        return {
            "id": self.element_id,
            "type": self.component_type,
            "name": self.element_name,
            "text": self.text,
            "x": self.x,
            "y": self.y,
            "width": self.element_width,
            "height": self.element_height,
            "fill_color": self.fill_color,
            "text_color": self.text_color,
            "border_color": self.border_color,
            "font_family": self.font_family,
            "font_size": self.font_size,
            "corner_radius": self.corner_radius,
        }

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect().adjusted(1, 1, -1, -1)
        component = self.component_type

        fill = QColor(self.fill_color)
        text_color = QColor(self.text_color)
        border = QColor(self.border_color)

        if component in ("label", "icon"):
            painter.setPen(text_color)
            painter.setFont(QFont(self.font_family, self.font_size))
            painter.drawText(
                rect,
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                self.text,
            )

        elif component == "checkbox":
            box_size = min(18, max(12, rect.height() - 8))
            box = QRect(4, (rect.height() - box_size) // 2, box_size, box_size)

            painter.setPen(QPen(border, 1.4))
            painter.setBrush(QColor("#172536"))
            painter.drawRoundedRect(box, 4, 4)

            painter.setPen(text_color)
            painter.setFont(QFont(self.font_family, self.font_size))
            painter.drawText(
                QRect(box.right() + 10, 0, rect.width() - box.right() - 10, rect.height()),
                Qt.AlignmentFlag.AlignVCenter,
                self.text,
            )

        elif component == "switch":
            track_width = min(42, rect.width() // 3)
            track_height = min(22, rect.height() - 4)
            track = QRect(
                4,
                (rect.height() - track_height) // 2,
                track_width,
                track_height,
            )

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(fill)
            painter.drawRoundedRect(track, track_height // 2, track_height // 2)

            knob_size = track_height - 6
            painter.setBrush(QColor("#FFFFFF"))
            painter.drawEllipse(
                track.x() + track.width() - knob_size - 3,
                track.y() + 3,
                knob_size,
                knob_size,
            )

            painter.setPen(text_color)
            painter.setFont(QFont(self.font_family, self.font_size))
            painter.drawText(
                QRect(track.right() + 10, 0, rect.width() - track.right() - 10, rect.height()),
                Qt.AlignmentFlag.AlignVCenter,
                self.text,
            )

        elif component == "slider":
            center_y = rect.center().y()
            line = QRect(6, center_y - 2, max(10, rect.width() - 12), 4)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#33485f"))
            painter.drawRoundedRect(line, 2, 2)

            painter.setBrush(fill)
            painter.drawRoundedRect(
                QRect(line.x(), line.y(), line.width() // 2, line.height()),
                2,
                2,
            )
            painter.drawEllipse(
                line.x() + line.width() // 2 - 7,
                center_y - 7,
                14,
                14,
            )

        elif component == "image":
            painter.setPen(QPen(border, 1))
            painter.setBrush(QColor("#172536"))
            painter.drawRoundedRect(rect, self.corner_radius, self.corner_radius)

            painter.setPen(QColor("#9AAFC1"))
            painter.setFont(QFont(self.font_family, 11))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "▧\n" + self.text)

        elif component == "table":
            painter.setPen(QPen(border, 1))
            painter.setBrush(QColor("#172536"))
            painter.drawRoundedRect(rect, self.corner_radius, self.corner_radius)

            painter.setPen(QPen(QColor("#33485f"), 1))
            row_height = max(24, rect.height() // 4)
            column_width = max(40, rect.width() // 3)

            for row in range(1, 4):
                y = row * row_height
                if y < rect.height():
                    painter.drawLine(0, y, rect.width(), y)

            for column in range(1, 3):
                x = column * column_width
                if x < rect.width():
                    painter.drawLine(x, 0, x, rect.height())

            painter.setPen(text_color)
            painter.setFont(QFont(self.font_family, 10))
            painter.drawText(
                QRect(8, 2, rect.width() - 16, row_height - 2),
                Qt.AlignmentFlag.AlignVCenter,
                self.text,
            )

        else:
            painter.setPen(QPen(border, 1))
            painter.setBrush(fill)
            painter.drawRoundedRect(
                rect,
                self.corner_radius,
                self.corner_radius,
            )

            if self.text:
                painter.setPen(text_color)
                painter.setFont(QFont(self.font_family, self.font_size))
                painter.drawText(
                    rect.adjusted(6, 2, -6, -2),
                    Qt.AlignmentFlag.AlignCenter,
                    self.text,
                )

        if self.selected_state and self.interactive:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor("#38bdf8"), 1.5, Qt.PenStyle.DashLine))
            painter.drawRect(self.rect().adjusted(1, 1, -2, -2))

            painter.setPen(QPen(QColor("#FFFFFF"), 1))
            painter.setBrush(QColor("#38bdf8"))
            handle_size = 7
            painter.drawRect(
                self.width() - handle_size,
                self.height() - handle_size,
                handle_size,
                handle_size,
            )

    def mousePressEvent(self, event):
        if not self.interactive:
            return

        if event.button() == Qt.MouseButton.LeftButton:
            if self.canvas.tool == "hand":
                self.canvas.start_pan(event.globalPosition().toPoint())
                event.accept()
                return

            self.canvas.select_element(self)

            self.drag_global_position = event.globalPosition().toPoint()
            self.drag_start_x = self.x
            self.drag_start_y = self.y
            self.drag_start_width = self.element_width
            self.drag_start_height = self.element_height

            handle_area = QRect(
                self.width() - 14,
                self.height() - 14,
                14,
                14,
            )

            self.resizing = handle_area.contains(event.position().toPoint())
            self.dragging = not self.resizing
            event.accept()
            return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if not self.interactive:
            return

        if self.canvas.tool == "hand" and self.canvas.pan_active:
            self.canvas.update_pan(event.globalPosition().toPoint())
            event.accept()
            return

        if event.buttons() & Qt.MouseButton.LeftButton:
            current_global_position = event.globalPosition().toPoint()
            delta = current_global_position - self.drag_global_position
            zoom = max(0.1, self.canvas.zoom)

            if self.resizing:
                self.element_width = max(
                    30,
                    self.drag_start_width + round(delta.x() / zoom),
                )
                self.element_height = max(
                    24,
                    self.drag_start_height + round(delta.y() / zoom),
                )
                self.update_geometry()
                return

            if self.dragging:
                self.x = max(0, self.drag_start_x + round(delta.x() / zoom))
                self.y = max(0, self.drag_start_y + round(delta.y() / zoom))
                self.update_geometry()
                return

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if not self.interactive:
            return

        if event.button() == Qt.MouseButton.LeftButton:
            if self.canvas.tool == "hand":
                self.canvas.end_pan()
                event.accept()
                return

            changed = self.dragging or self.resizing
            self.dragging = False
            self.resizing = False

            if changed:
                self.canvas.element_changed.emit(self)
                self.canvas.document_changed.emit()
                self.canvas.hierarchy_changed.emit()

            event.accept()
            return

        super().mouseReleaseEvent(event)