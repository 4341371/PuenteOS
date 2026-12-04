"""Cajón de Pintura con lienzo propio y herramientas básicas."""

from __future__ import annotations

from random import choice

from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen
from PySide6.QtWidgets import (
    QColorDialog, QComboBox, QFileDialog, QLabel, QSlider,
    QWidget,
)

from apps.base_app import AppWindow


class PaintCanvas(QWidget):
    """Lienzo que dibuja con QPainter."""

    def __init__(self) -> None:
        super().__init__()
        self.image = QImage(900, 600, QImage.Format.Format_RGB32)
        self.image.fill(Qt.GlobalColor.white)
        self.drawing = False
        self.last = QPoint()
        self.color = QColor("#1E40AF")
        self.size = 8

    def paintEvent(self, event: object) -> None:
        painter = QPainter(self)
        painter.drawImage(QRect(0, 0, self.width(), self.height()), self.image)

    def mousePressEvent(self, event: object) -> None:
        self.drawing = True
        self.last = event.position().toPoint()

    def mouseMoveEvent(self, event: object) -> None:
        if not self.drawing:
            return
        painter = QPainter(self.image)
        painter.setPen(QPen(self.color, self.size, Qt.PenStyle.SolidLine,
                           Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        point = event.position().toPoint()
        painter.drawLine(self.last, point)
        self.last = point
        self.update()

    def mouseReleaseEvent(self, event: object) -> None:
        self.drawing = False


class PaintApp(AppWindow):
    """Aplicación de dibujo con color, tamaño y exportación."""

    def __init__(self) -> None:
        super().__init__("Cajón de Pintura", 900, 650)
        self.canvas = PaintCanvas()
        self.tool = QComboBox()
        self.tool.addItems(["Pincel", "Lápiz", "Borrador", "Explosión"])
        self.tool.currentTextChanged.connect(self.change_tool)
        self.color_label = QLabel("Color")
        self.color_label.mousePressEvent = lambda _: self.choose_color()
        self.size = QSlider(Qt.Orientation.Horizontal)
        self.size.setRange(1, 100)
        self.size.setValue(8)
        self.size.valueChanged.connect(lambda value: setattr(self.canvas, "size", value))

        panel = QWidget()
        from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QPushButton
        top = QHBoxLayout(panel)
        top.addWidget(self.tool)
        top.addWidget(self.color_label)
        top.addWidget(self.size)
        export = QPushButton("Exportar")
        export.clicked.connect(self.export)
        top.addWidget(export)
        outer = QVBoxLayout()
        outer.addWidget(panel)
        outer.addWidget(self.canvas)
        container = QWidget()
        container.setLayout(outer)
        self.set_app_widget(container)

    def choose_color(self) -> None:
        """Abre el selector de color."""
        color = QColorDialog.getColor(self.canvas.color, self)
        if color.isValid():
            self.canvas.color = color

    def change_tool(self, name: str) -> None:
        """Cambia el comportamiento simple del pincel."""
        if name == "Borrador":
            self.canvas.color = QColor("white")
        elif name == "Explosión":
            self.canvas.color = choice((QColor("#DC2626"), QColor("#FACC15"), QColor("#F97316")))

    def export(self) -> None:
        """Exporta el lienzo a PNG o JPG."""
        path, _ = QFileDialog.getSaveFileName(self, "Exportar dibujo", "dibujo.png", "PNG (*.png);;JPG (*.jpg)")
        if path:
            self.canvas.image.save(path)
