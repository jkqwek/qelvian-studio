from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import (
    QColor,
    QFont,
    QIcon,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)


def create_icon(name: str, color: str = "#9ADFFF") -> QIcon:
    size = 24
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    icon_color = QColor(color)
    pen = QPen(icon_color, 1.8)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)

    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)

    if name == "select":
        path = QPainterPath()
        path.moveTo(5, 3)
        path.lineTo(5, 19)
        path.lineTo(9, 15)
        path.lineTo(12, 22)
        path.lineTo(15, 20)
        path.lineTo(12, 13)
        path.lineTo(19, 13)
        path.closeSubpath()
        painter.setBrush(icon_color)
        painter.drawPath(path)

    elif name == "hand":
        path = QPainterPath()
        path.moveTo(7, 12)
        path.lineTo(7, 6)
        path.cubicTo(7, 3, 11, 3, 11, 6)
        path.lineTo(11, 11)
        path.lineTo(11, 5)
        path.cubicTo(11, 2, 15, 2, 15, 5)
        path.lineTo(15, 11)
        path.lineTo(15, 7)
        path.cubicTo(15, 4, 19, 4, 19, 7)
        path.lineTo(19, 14)
        path.cubicTo(19, 20, 15, 22, 11, 21)
        path.cubicTo(8, 20, 6, 17, 4, 15)
        path.cubicTo(2, 12, 5, 10, 7, 12)
        painter.drawPath(path)

    elif name == "frame":
        painter.drawLine(4, 9, 4, 4)
        painter.drawLine(4, 4, 9, 4)
        painter.drawLine(15, 4, 20, 4)
        painter.drawLine(20, 4, 20, 9)
        painter.drawLine(4, 15, 4, 20)
        painter.drawLine(4, 20, 9, 20)
        painter.drawLine(15, 20, 20, 20)
        painter.drawLine(20, 20, 20, 15)
        painter.drawLine(8, 8, 16, 8)
        painter.drawLine(8, 12, 16, 12)
        painter.drawLine(8, 16, 16, 16)

    elif name == "shape":
        painter.drawRoundedRect(QRect(4, 5, 16, 14), 2, 2)

    elif name == "text":
        painter.setFont(QFont("Arial", 17, QFont.Weight.Bold))
        painter.drawText(QRect(2, 1, 20, 22), Qt.AlignmentFlag.AlignCenter, "T")

    elif name == "components":
        for x, y in ((12, 3), (5, 12), (19, 12), (12, 21)):
            path = QPainterPath()
            path.moveTo(x, y - 3)
            path.lineTo(x + 3, y)
            path.lineTo(x, y + 3)
            path.lineTo(x - 3, y)
            path.closeSubpath()
            painter.drawPath(path)

    elif name == "grid":
        for x in (5, 12, 19):
            for y in (5, 12, 19):
                painter.drawRoundedRect(QRect(x - 2, y - 2, 4, 4), 0.8, 0.8)

    elif name == "undo":
        path = QPainterPath()
        path.moveTo(8, 7)
        path.lineTo(3, 11)
        path.lineTo(8, 15)
        path.moveTo(4, 11)
        path.lineTo(13, 11)
        path.cubicTo(20, 11, 21, 17, 18, 20)
        painter.drawPath(path)

    elif name == "redo":
        path = QPainterPath()
        path.moveTo(16, 7)
        path.lineTo(21, 11)
        path.lineTo(16, 15)
        path.moveTo(20, 11)
        path.lineTo(11, 11)
        path.cubicTo(4, 11, 3, 17, 6, 20)
        painter.drawPath(path)

    elif name == "zoom":
        painter.drawEllipse(QRect(3, 3, 13, 13))
        painter.drawLine(14, 14, 21, 21)

    elif name == "preview":
        path = QPainterPath()
        path.moveTo(8, 5)
        path.lineTo(19, 12)
        path.lineTo(8, 19)
        path.closeSubpath()
        painter.setBrush(icon_color)
        painter.drawPath(path)

    elif name == "chevron-down":
        path = QPainterPath()
        path.moveTo(6, 9)
        path.lineTo(12, 15)
        path.lineTo(18, 9)
        painter.drawPath(path)

    elif name == "container":
        painter.drawRoundedRect(QRect(4, 4, 16, 16), 2, 2)
        painter.drawLine(8, 8, 16, 8)
        painter.drawLine(8, 12, 16, 12)
        painter.drawLine(8, 16, 13, 16)

    elif name == "button":
        painter.drawRoundedRect(QRect(3, 7, 18, 10), 3, 3)
        painter.drawLine(8, 12, 16, 12)

    elif name == "card":
        painter.drawRoundedRect(QRect(3, 4, 18, 16), 2, 2)
        painter.drawLine(4, 9, 20, 9)
        painter.drawLine(7, 13, 17, 13)
        painter.drawLine(7, 16, 14, 16)

    elif name == "label":
        painter.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        painter.drawText(QRect(1, 2, 22, 20), Qt.AlignmentFlag.AlignCenter, "Aa")

    elif name == "input":
        painter.drawRoundedRect(QRect(3, 5, 18, 14), 2, 2)
        painter.drawLine(8, 8, 8, 16)

    elif name == "image":
        painter.drawRoundedRect(QRect(3, 4, 18, 16), 2, 2)
        painter.drawEllipse(QRect(7, 7, 3, 3))
        path = QPainterPath()
        path.moveTo(5, 17)
        path.lineTo(10, 12)
        path.lineTo(13, 15)
        path.lineTo(16, 11)
        path.lineTo(20, 17)
        painter.drawPath(path)

    elif name == "checkbox":
        painter.drawRoundedRect(QRect(4, 4, 16, 16), 2, 2)
        path = QPainterPath()
        path.moveTo(7, 12)
        path.lineTo(10, 15)
        path.lineTo(17, 8)
        painter.drawPath(path)

    elif name == "switch":
        painter.drawRoundedRect(QRect(2, 6, 20, 12), 6, 6)
        painter.setBrush(icon_color)
        painter.drawEllipse(QRect(12, 8, 8, 8))

    elif name == "dropdown":
        painter.drawRoundedRect(QRect(3, 5, 18, 14), 2, 2)
        path = QPainterPath()
        path.moveTo(14, 10)
        path.lineTo(17, 13)
        path.lineTo(20, 10)
        painter.drawPath(path)

    elif name == "slider":
        painter.drawLine(3, 12, 21, 12)
        painter.drawLine(7, 9, 7, 15)
        painter.drawLine(17, 9, 17, 15)
        painter.setBrush(icon_color)
        painter.drawEllipse(QRect(10, 8, 8, 8))

    elif name == "table":
        painter.drawRoundedRect(QRect(3, 4, 18, 16), 1, 1)
        painter.drawLine(3, 10, 21, 10)
        painter.drawLine(3, 15, 21, 15)
        painter.drawLine(9, 4, 9, 20)
        painter.drawLine(15, 4, 15, 20)

    elif name == "icon":
        path = QPainterPath()
        path.moveTo(12, 3)
        path.lineTo(14.5, 9)
        path.lineTo(21, 9.5)
        path.lineTo(16, 14)
        path.lineTo(17.5, 21)
        path.lineTo(12, 17.5)
        path.lineTo(6.5, 21)
        path.lineTo(8, 14)
        path.lineTo(3, 9.5)
        path.lineTo(9.5, 9)
        path.closeSubpath()
        painter.drawPath(path)

    painter.end()
    return QIcon(pixmap)