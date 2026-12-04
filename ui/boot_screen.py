"""Pantalla de arranque paródica de puenteOS."""

from __future__ import annotations

import random

from PySide6.QtCore import QPropertyAnimation, QSequentialAnimationGroup, QTimer, Qt
from PySide6.QtWidgets import QLabel, QProgressBar, QVBoxLayout, QWidget


class BootScreen(QWidget):
    """Muestra el arranque durante aproximadamente cuatro segundos."""

    FRASES = (
        "Inflando la calva...", "Convocando a la TIA...",
        "Destruyendo archivos inocentes...", "Cargando el 141...",
    )

    def __init__(self) -> None:
        super().__init__(None)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setStyleSheet(
            "background:qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            "stop:0 #07508a, stop:0.48 #08a8df, stop:1 #063b83); color:white;"
        )
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title = QLabel("puenteOS")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-family:Bangers,Impact; font-size:72px; color:#FFFFFF;")
        calva = QLabel("◉")
        calva.setAlignment(Qt.AlignmentFlag.AlignCenter)
        calva.setStyleSheet("font-size:96px; color:#1E40AF;")
        self.frase = QLabel(random.choice(self.FRASES))
        self.frase.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.progress = QProgressBar()
        self.progress.setFixedWidth(420)
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(title)
        layout.addWidget(calva)
        layout.addWidget(self.frase)
        layout.addWidget(self.progress)

        self.value = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance)
        self.timer.start(70)
        self.text_timer = QTimer(self)
        self.text_timer.timeout.connect(self.rotate_text)
        self.text_timer.start(1500)

    def rotate_text(self) -> None:
        """Cambia una frase cómica periódicamente."""
        self.frase.setText(random.choice(self.FRASES))

    def advance(self) -> None:
        """Avanza la barra y abre el bloqueo al finalizar."""
        self.value = min(100, self.value + 2)
        self.progress.setValue(self.value)
        if self.value == 100:
            self.timer.stop()
            QTimer.singleShot(500, self.open_lock)

    def open_lock(self) -> None:
        """Transiciona desde arranque hacia la pantalla de bloqueo."""
        fade = QPropertyAnimation(self, b"windowOpacity")
        fade.setDuration(500)
        fade.setStartValue(1.0)
        fade.setEndValue(0.0)
        fade.finished.connect(self.launch_lock)
        fade.start()
        self.fade = fade

    def launch_lock(self) -> None:
        """Crea y muestra LockScreen."""
        from ui.lock_screen import LockScreen
        self.lock = LockScreen()
        self.lock.showFullScreen()
        self.close()
