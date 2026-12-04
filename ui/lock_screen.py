"""Pantalla de bloqueo con desbloqueo mediante arrastre."""

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import QPoint, QTimer
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class LockScreen(QWidget):
    """Muestra reloj y permite desbloquear arrastrando hacia arriba."""

    def __init__(self) -> None:
        super().__init__(None)
        self.setStyleSheet(
            "background:qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            "stop:0 #07508a, stop:0.46 #08a8df, stop:1 #063b83); color:white;"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(80, 80, 80, 80)
        self.time_label = QLabel()
        self.time_label.setStyleSheet("font-size:86px; font-weight:700;")
        self.date_label = QLabel()
        self.date_label.setStyleSheet("font-size:24px;")
        hint = QLabel("Desliza hacia arriba para desbloquear")
        hint.setStyleSheet("font-size:18px; margin-top:120px;")
        layout.addWidget(self.time_label)
        layout.addWidget(self.date_label)
        layout.addStretch()
        layout.addWidget(hint)
        self.drag_start: QPoint | None = None

        timer = QTimer(self)
        timer.timeout.connect(self.update_clock)
        timer.start(1000)
        self.update_clock()

    def update_clock(self) -> None:
        """Actualiza reloj y fecha."""
        now = datetime.now()
        self.time_label.setText(now.strftime("%H:%M"))
        self.date_label.setText(now.strftime("%A, %d de %B"))

    def mousePressEvent(self, event: QMouseEvent) -> None:
        self.drag_start = event.position().toPoint()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if self.drag_start is not None:
            distance = event.position().y() - self.drag_start.y()
            if distance < -80:
                self.open_login()
        self.drag_start = None

    def open_login(self) -> None:
        """Abre la pantalla de inicio de sesión."""
        from ui.login_screen import LoginScreen
        self.login = LoginScreen()
        self.login.showFullScreen()
        self.close()
