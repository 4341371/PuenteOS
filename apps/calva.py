"""Estadísticas de la calva de Mortadelo."""

from __future__ import annotations

from PySide6.QtCore import QPropertyAnimation
from PySide6.QtGui import QPainter, QPixmap
from PySide6.QtWidgets import (
    QFileDialog, QFormLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

from apps.base_app import AppWindow


class CalvaApp(AppWindow):
    """Muestra datos oficiales y genera un certificado."""

    def __init__(self) -> None:
        super().__init__("Mi Calva", 700, 500)
        panel = QWidget()
        layout = QVBoxLayout(panel)
        head = QLabel("◉")
        head.setAlignment(__import__("PySide6.QtCore", fromlist=["Qt"]).Qt.AlignmentFlag.AlignCenter)
        head.setStyleSheet("font-size:150px; color:#1E40AF;")
        layout.addWidget(head)

        form = QFormLayout()
        form.addRow("Brillo", QLabel("98%"))
        form.addRow("Tamaño", QLabel("∞"))
        form.addRow("Pelo", QLabel("0.0 mm"))
        form.addRow("Temperatura", QLabel("36.5 °C"))
        form.addRow("Última lluvia", QLabel("nunca"))
        layout.addLayout(form)

        pulir = QPushButton("Pulir")
        pulir.clicked.connect(lambda: head.setStyleSheet("font-size:150px; color:#FACC15;"))
        certificado = QPushButton("Certificado")
        certificado.clicked.connect(self.generate_certificate)
        layout.addWidget(pulir)
        layout.addWidget(certificado)
        self.set_app_widget(panel)

    def generate_certificate(self) -> None:
        """Genera y guarda una imagen con el certificado oficial."""
        image = QPixmap(800, 500)
        image.fill(__import__("PySide6.QtGui", fromlist=["QColor"]).QColor("#FFFFFF"))
        painter = QPainter(image)
        painter.setPen(__import__("PySide6.QtGui", fromlist=["QColor"]).QColor("#1E40AF"))
        painter.drawText(80, 150, "CERTIFICADO OFICIAL DE CALVA")
        painter.drawText(80, 220, "Mortadelo Sins — Nº 141")
        painter.end()
        path, _ = QFileDialog.getSaveFileName(self, "Guardar certificado", "calva_141.png", "PNG (*.png)")
        if path:
            image.save(path)
