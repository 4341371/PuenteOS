"""Animación de apagado que nunca afecta al equipo real."""

from __future__ import annotations

from PySide6.QtCore import QPropertyAnimation, QTimer, Qt
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QVBoxLayout, QWidget


class ShutdownScreen(QWidget):
    """Muestra PUM y después ofrece encender solo cerrando puenteOS."""

    def __init__(self) -> None:
        super().__init__(None)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setStyleSheet("background:#050505; color:white;")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.message = QLabel("💥 ¡PUM!")
        self.message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.message.setStyleSheet("font-size:72px;")
        layout.addWidget(self.message)
        self.power = QPushButton("Encender")
        self.power.hide()
        self.power.clicked.connect(QApplication.quit)
        layout.addWidget(self.power)
        QTimer.singleShot(1800, self.finish)

    def finish(self) -> None:
        """Finaliza la animación y cierra desde el botón explícito."""
        self.message.setText("puenteOS se ha apagado. (Por fin.)")
        self.message.setStyleSheet("font-size:32px;")
        self.power.show()
