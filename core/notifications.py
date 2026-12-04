"""Centro de notificaciones y bandeja del sistema."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QFrame, QLabel, QListWidget, QPushButton, QVBoxLayout,
)


class NotificationsPanel(QFrame):
    """Panel lateral con noticias absurdas de la TIA."""

    def __init__(self, desktop: object) -> None:
        super().__init__(desktop)
        self.resize(340, 520)
        self.move(desktop.width() - 356, 20)
        self.setObjectName("notificationPanel")
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Centro de vergüenzas"))
        self.list = QListWidget()
        self.list.addItems([
            "¡Explosión detectada en el sector 7!",
            "Frodo ha sido avistado. (O no.)",
            "Tu calva necesita hidratación.",
        ])
        layout.addWidget(self.list)
        clear = QPushButton("Borrar todas las vergüenzas")
        clear.clicked.connect(self.list.clear)
        layout.addWidget(clear)
