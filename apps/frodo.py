"""Juego absurdamente imposible de encontrar a Frodo."""

from __future__ import annotations

from random import randint

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (
    QGridLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

from apps.base_app import AppWindow


class FrodoApp(AppWindow):
    """Busca una celda entre sesenta y cuatro opciones."""

    def __init__(self) -> None:
        super().__init__("Frodo.exe", 620, 640)
        panel = QWidget()
        layout = QVBoxLayout(panel)
        self.status = QLabel("Nivel de paranoia: 0")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status)
        grid = QGridLayout()
        self.paranoia = 0
        self.frodo = randint(0, 63)
        for index in range(64):
            button = QPushButton("?")
            button.clicked.connect(lambda _, i=index: self.check(i))
            grid.addWidget(button, index // 8, index % 8)
        layout.addLayout(grid)
        self.set_app_widget(panel)

    def check(self, index: int) -> None:
        """Comprueba si la celda contiene a Frodo."""
        self.paranoia += 1
        if index == self.frodo:
            self.status.setText("¡¡¡LO HE ENCONTRADO!!! (Era una trampa.)")
            old = self.palette()
            palette = QPalette(old)
            palette.setColor(QPalette.ColorRole.Window, QColor("#DC2626"))
            self.setPalette(palette)
            QTimer.singleShot(3000, lambda: self.setPalette(old))
        else:
            self.status.setText("No está. (Seguro que no.)")
        self.status.setText(f"Nivel de paranoia: {self.paranoia}")
