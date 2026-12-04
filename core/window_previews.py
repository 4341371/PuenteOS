"""Miniaturas emergentes para grupos de ventanas de la barra."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QToolButton, QVBoxLayout


class WindowPreviewPopup(QFrame):
    """Tarjetas con capturas en vivo de ventanas abiertas."""

    def __init__(self, desktop: Any, app_id: str, windows: list[Any]) -> None:
        super().__init__(desktop)
        self.desktop = desktop
        self.setObjectName("windowPreview")
        self.setMouseTracking(True)
        shown_windows = windows[-3:]
        self.setFixedSize(204 * len(shown_windows) + 18, 158)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)
        layout.addWidget(QLabel(self._group_title(app_id)))
        row = QHBoxLayout()
        row.setSpacing(8)
        for index, window in enumerate(shown_windows):
            button = QToolButton(self)
            title = getattr(getattr(window, "title_label", None), "text", lambda: app_id)()
            button.setText(title or f"Ventana {index + 1}")
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            button.setIcon(QIcon(window.grab().scaled(
                QSize(174, 98), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )))
            button.setIconSize(QSize(174, 98))
            button.setFixedSize(190, 126)
            button.clicked.connect(lambda _, target=window: self.activate(target))
            row.addWidget(button)
        layout.addLayout(row)

    @staticmethod
    def _group_title(app_id: str) -> str:
        """Devuelve un encabezado legible para el grupo."""
        return f"Vistas previas · {app_id} (sin huellas dactilares, por favor)"

    def activate(self, window: Any) -> None:
        """Restaura la ventana seleccionada y cierra la miniatura."""
        self.desktop.window_manager.focus_window(window)
        self.close()
        self.desktop._window_preview = None

    def enterEvent(self, event: Any) -> None:
        self.desktop._preview_hide_timer.stop()
        super().enterEvent(event)

    def leaveEvent(self, event: Any) -> None:
        self.desktop.schedule_hide_preview()
        super().leaveEvent(event)
