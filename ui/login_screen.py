"""Inicio de sesión con PIN persistente."""

from __future__ import annotations

import hashlib

from PySide6.QtCore import QPropertyAnimation, QPoint, QEasingCurve, Qt
from PySide6.QtWidgets import (
    QComboBox, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget,
)

from PySide6.QtCore import QSettings


class LoginScreen(QWidget):
    """Valida el PIN y abre el escritorio."""

    def __init__(self) -> None:
        super().__init__(None)
        self.setWindowFlag(self.windowFlags())
        self.setStyleSheet(
            "background:qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            "stop:0 #07508a, stop:0.46 #08a8df, stop:1 #063b83); color:white;"
        )
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar = QLabel("◉")
        avatar.setFixedSize(96, 96)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setStyleSheet("border-radius:48px; background:#1E40AF; font-size:58px;")
        layout.addWidget(avatar)

        name = QLabel("Mortadelo Sins")
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name.setStyleSheet("font-size:24px; font-weight:bold;")
        layout.addWidget(name)
        self.users = QComboBox()
        self.users.addItems(["Mortadelo Sins", "Invitado de la TIA"])
        self.users.setFixedWidth(300)
        layout.addWidget(self.users)
        self.pin = QLineEdit()
        self.pin.setEchoMode(QLineEdit.EchoMode.Password)
        self.pin.setPlaceholderText("PIN")
        self.pin.setFixedWidth(300)
        self.pin.returnPressed.connect(self.check_pin)
        layout.addWidget(self.pin)
        self.status = QLabel()
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status)
        button = QPushButton("Entrar")
        button.setFixedWidth(300)
        button.clicked.connect(self.check_pin)
        layout.addWidget(button)

        settings = QSettings("puenteOS", "MortadeloSins")
        self.expected = settings.value("login_pin_hash", "")

    def check_pin(self) -> None:
        """Comprueba el hash SHA-256 del PIN almacenado."""
        pin = hashlib.sha256(self.pin.text().encode()).hexdigest()
        if not self.expected:
            settings = QSettings("puenteOS", "MortadeloSins")
            settings.setValue("login_pin_hash", pin)
            settings.sync()
            self.expected = pin
        if pin == self.expected:
            self.status.setText("¡Ja!")
            fade = QPropertyAnimation(self, b"windowOpacity")
            fade.setDuration(300)
            fade.setStartValue(1.0)
            fade.setEndValue(0.0)
            fade.finished.connect(self.open_desktop)
            fade.start()
            self.fade = fade
        else:
            self.status.setText("¡Maldito sea! PIN incorrecto.")
            shake = QPropertyAnimation(self, b"pos")
            shake.setDuration(250)
            shake.setStartValue(self.pos())
            shake.setKeyValueAt(0.25, self.pos() + QPoint(12, 0))
            shake.setKeyValueAt(0.75, self.pos() - QPoint(12, 0))
            shake.setEndValue(self.pos())
            shake.setEasingCurve(QEasingCurve.OutCubic)
            shake.start()
            self.shake = shake

    def open_desktop(self) -> None:
        """Abre el escritorio completo."""
        from core.desktop import Desktop
        self.desktop = Desktop()
        self.desktop.showFullScreen()
        self.close()
