from PySide6.QtCore import QRect
from PySide6.QtGui import QPainter, QPen, QColor, QFont


class CanvasPainter:
    RULER_SIZE = 24
    GRID_STEP = 20
    RULER_MINOR_STEP = 10
    RULER_MAJOR_STEP = 100

    def _draw_grid(self, painter):
        if not self.show_grid:
            return

        ruler = self.RULER_SIZE
        step = max(4, round(self.GRID_STEP * self.zoom))
        major_step = max(step, round(100 * self.zoom))

        painter.save()

        painter.setClipRect(
            QRect(
                ruler,
                ruler,
                max(0, self.width() - ruler),
                max(0, self.height() - ruler),
            )
        )

        painter.setPen(QPen(QColor("#1b2c40"), 1))

        for x in range(ruler, self.width(), step):
            painter.drawLine(
                x,
                ruler,
                x,
                self.height(),
            )

        for y in range(ruler, self.height(), step):
            painter.drawLine(
                ruler,
                y,
                self.width(),
                y,
            )

        painter.setPen(QPen(QColor("#263d55"), 1))

        for x in range(ruler, self.width(), major_step):
            painter.drawLine(
                x,
                ruler,
                x,
                self.height(),
            )

        for y in range(ruler, self.height(), major_step):
            painter.drawLine(
                ruler,
                y,
                self.width(),
                y,
            )

        painter.restore()

    def _draw_rulers(self, painter):
        ruler = self.RULER_SIZE

        painter.fillRect(
            QRect(ruler, 0, self.width() - ruler, ruler),
            QColor("#111f2e"),
        )

        painter.fillRect(
            QRect(0, ruler, ruler, self.height() - ruler),
            QColor("#111f2e"),
        )

        painter.fillRect(
            QRect(0, 0, ruler, ruler),
            QColor("#0b1523"),
        )

        painter.setPen(QPen(QColor("#263b50"), 1))

        painter.drawLine(
            ruler,
            ruler - 1,
            self.width(),
            ruler - 1,
        )

        painter.drawLine(
            ruler - 1,
            ruler,
            ruler - 1,
            self.height(),
        )

        painter.setFont(QFont("Inter", 7))

        zoom = max(0.1, self.zoom)

        minor_step = max(
            3,
            round(self.RULER_MINOR_STEP * zoom),
        )

        major_step = max(
            minor_step,
            round(self.RULER_MAJOR_STEP * zoom),
        )

        for x in range(ruler, self.width(), minor_step):
            relative_x = x - ruler
            is_major = relative_x % major_step < minor_step
            tick_height = 9 if is_major else 4

            painter.setPen(
                QPen(
                    QColor("#7892aa")
                    if is_major
                    else QColor("#3b5269"),
                    1,
                )
            )

            painter.drawLine(
                x,
                ruler - tick_height,
                x,
                ruler - 1,
            )

            if is_major:
                value = round(relative_x / zoom)
                painter.setPen(QColor("#9aafc1"))
                painter.drawText(x + 3, 10, str(value))

        for y in range(ruler, self.height(), minor_step):
            relative_y = y - ruler
            is_major = relative_y % major_step < minor_step
            tick_width = 9 if is_major else 4

            painter.setPen(
                QPen(
                    QColor("#7892aa")
                    if is_major
                    else QColor("#3b5269"),
                    1,
                )
            )

            painter.drawLine(
                ruler - tick_width,
                y,
                ruler - 1,
                y,
            )

            if is_major:
                value = round(relative_y / zoom)

                painter.save()
                painter.translate(10, y - 3)
                painter.rotate(-90)
                painter.setPen(QColor("#9aafc1"))
                painter.drawText(0, 0, str(value))
                painter.restore()

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.fillRect(
            self.rect(),
            QColor("#0D1520"),
        )

        self._draw_grid(painter)
        self._draw_rulers(painter)