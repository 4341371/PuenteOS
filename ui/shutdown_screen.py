"""Pantalla de apagado fullscreen con la fotografía elegida por el usuario."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QVBoxLayout, QWidget


class ShutdownScreen(QWidget):
    """Muestra la foto a pantalla completa; el PC anfitrión sigue encendido."""

    def __init__(self) -> None:
        super().__init__(None)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setObjectName("shutdownScreen")
        image_path = Path(__file__).resolve().parents[1] / "foto.png"
        self.background = QPixmap(str(image_path)) if image_path.is_file() else QPixmap()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 28)
        layout.addStretch(1)

        self.message = QLabel("puenteOS se ha apagado. (Por fin.)")
        self.message.setObjectName("shutdownMessage")
        self.message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.message.setWordWrap(True)
        self.message.setMinimumWidth(420)
        self.message.setMaximumWidth(700)
        self.message.setStyleSheet(
            "color:white; background:rgba(8,28,48,190); border:1px solid "
            "rgba(255,255,255,150); border-radius:12px; padding:12px 20px; "
            "font-size:18pt; font-weight:bold;"
        )
        layout.addWidget(self.message, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addSpacing(14)

        self.power = QPushButton("Encender puenteOS")
        self.power.setObjectName("shutdownPowerButton")
        self.power.setFixedSize(220, 48)
        self.power.setStyleSheet(
            "QPushButton { color:white; background:rgba(20,75,120,225); "
            "border:1px solid rgba(255,255,255,200); border-radius:8px; "
            "font-size:13pt; font-weight:bold; }"
            "QPushButton:hover { background:rgba(35,120,175,245); }"
        )
        self.power.clicked.connect(QApplication.quit)
        layout.addWidget(self.power, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addStretch(1)

    def paintEvent(self, event: object) -> None:
        """Cubre la pantalla con la foto sin deformarla y añade velo legible."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        bounds = self.rect()
        if self.background.isNull():
            painter.fillRect(bounds, QColor("#07508a"))
        else:
            cover = self.background.scaled(
                bounds.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            source = QRect(
                max(0, (cover.width() - bounds.width()) // 2),
                max(0, (cover.height() - bounds.height()) // 2),
                bounds.width(), bounds.height(),
            )
            painter.setOpacity(0.42)
            painter.drawPixmap(bounds, cover, source)
            painter.setOpacity(1.0)

        shade = QLinearGradient(0, 0, 0, bounds.height())
        shade.setColorAt(0.0, QColor(4, 20, 38, 35))
        shade.setColorAt(0.55, QColor(4, 20, 38, 25))
        shade.setColorAt(1.0, QColor(4, 20, 38, 155))
        painter.fillRect(bounds, shade)

        if not self.background.isNull():
            # Fondo de pantalla lleno y, encima, la foto completa sin cortar a los agentes.
            target = QSize(int(bounds.width() * 0.82), int(bounds.height() * 0.82))
            portrait = self.background.scaled(
                target,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            x = (bounds.width() - portrait.width()) // 2
            y = (bounds.height() - portrait.height()) // 2
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(3, 17, 34, 120))
            painter.drawRoundedRect(x - 8, y - 8, portrait.width() + 16,
                                   portrait.height() + 16, 12, 12)
            painter.drawPixmap(x, y, portrait)

    def resizeEvent(self, event: object) -> None:
        """Ajusta el rótulo al ancho disponible en cada pantalla."""
        super().resizeEvent(event)
        self.message.setFixedWidth(max(420, min(700, self.width() - 60)))
