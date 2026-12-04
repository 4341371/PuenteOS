"""Pantalla azul paródica sin efectos sobre el sistema real."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class BlueScreen(QWidget):
    """Overlay visual cerrado por cualquier tecla o clic."""

    def __init__(self) -> None:
        super().__init__(None)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setStyleSheet("background:#1976D2; color:white;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(80, 80, 80, 80)
        title = QLabel(":(")
        title.setStyleSheet("font-size:96px;")
        text = QLabel("Tu sistema ha sufrido una explosión.\nNo te preocupes, Mortadelo lo arreglará. (O no.)")
        text.setStyleSheet("font-size:26px;")
        code = QLabel("Código: 0xDEADBEEF")
        code.setStyleSheet("font-size:18px;")
        layout.addWidget(title)
        layout.addWidget(text)
        layout.addWidget(code)
        layout.addStretch()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        self.close()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        self.close()
