"""Fondo Aero azul con una calva solar dibujada en QPainter."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient,
)
from PySide6.QtWidgets import QWidget


def paint_desktop_wallpaper(widget: QWidget) -> None:
    """Pinta el fondo del escritorio con rayos y un sol calvo original."""
    painter = QPainter(widget)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    bounds = widget.rect()
    sky = QLinearGradient(0, 0, bounds.width(), bounds.height())
    sky.setColorAt(0.0, QColor("#0879c9"))
    sky.setColorAt(0.42, QColor("#00a7e8"))
    sky.setColorAt(1.0, QColor("#063b83"))
    painter.fillRect(bounds, sky)

    painter.setPen(QPen(QColor(220, 247, 255, 34), max(1, bounds.width() // 900)))
    for offset in (0.62, 0.72, 0.84):
        path = QPainterPath()
        path.moveTo(bounds.width() * 0.28, bounds.height())
        path.cubicTo(bounds.width() * 0.52, bounds.height() * offset,
                     bounds.width() * 0.62, bounds.height() * 1.08,
                     bounds.width() * 0.96, bounds.height() * 0.91)
        painter.drawPath(path)

    cx, cy = bounds.width() * 0.60, bounds.height() * 0.47
    radius = min(bounds.width() * 0.17, bounds.height() * 0.27)
    painter.save()
    painter.setPen(QPen(QColor(231, 248, 255, 145), 2))
    painter.setBrush(QColor(47, 186, 239, 35))
    painter.drawEllipse(int(cx - radius * 1.16), int(cy - radius * 1.16),
                        int(radius * 2.32), int(radius * 2.32))
    head = QRadialGradient(cx - radius * 0.35, cy - radius * 0.45, radius * 1.5)
    for stop, color in ((0, "#fff9d6"), (0.38, "#ffe17b"),
                        (0.78, "#f5a928"), (1, "#d87520")):
        head.setColorAt(stop, QColor(color))
    painter.setPen(QPen(QColor(255, 244, 194, 225), 3))
    painter.setBrush(head)
    painter.drawEllipse(int(cx - radius), int(cy - radius),
                        int(radius * 2), int(radius * 2))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(255, 255, 255, 115))
    painter.drawEllipse(int(cx - radius * 0.55), int(cy - radius * 0.60),
                        int(radius * 0.58), int(radius * 0.22))
    painter.setPen(QPen(QColor(255, 250, 210, 185), max(1, int(radius * 0.025))))
    for angle in range(0, 360, 30):
        painter.save()
        painter.translate(cx, cy)
        painter.rotate(angle)
        painter.drawLine(0, int(-radius * 1.28), 0, int(-radius * 1.48))
        painter.restore()
    painter.restore()

    painter.setPen(QColor(255, 255, 255, 145))
    painter.setFont(QFont("Segoe UI", 9))
    painter.drawText(bounds.adjusted(0, 0, -18, -12),
                     Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom,
                     "puenteOS · edición caída en la sopa · TIA 141")
