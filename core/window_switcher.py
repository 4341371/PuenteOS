"""Selector visual de ventanas inspirado en Flip 3D."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QToolButton, QVBoxLayout


class WindowSwitcher(QFrame):
    """Muestra una fila de capturas y destaca la ventana seleccionada."""

    def __init__(self, desktop: Any, windows: list[Any], selected: int) -> None:
        super().__init__(desktop)
        self.setObjectName("windowSwitcher")
        first = max(0, min(selected - 3, len(windows) - 4))
        visible = windows[first:first + 4]
        self.setFixedSize(230 * len(visible) + 30, 220)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 8, 10, 10)
        title = QLabel("Flip 3D · el papeleo también tiene profundidad")
        title.setObjectName("switcherTitle")
        outer.addWidget(title)
        row = QHBoxLayout()
        row.setSpacing(8)
        self.buttons: list[QToolButton] = []
        for index, window in enumerate(visible, start=first):
            button = QToolButton(self)
            title_label = getattr(window, "title_label", None)
            button.setText(title_label.text() if title_label else "Ventana")
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            button.setIcon(QIcon(window.grab().scaled(
                QSize(200, 145), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )))
            button.setIconSize(QSize(200, 145))
            button.setFixedSize(216, 184)
            button.setProperty("selected", index == selected)
            button.clicked.connect(lambda _, target=window: self.activate(target))
            self.buttons.append(button)
            row.addWidget(button)
        outer.addLayout(row)

    def activate(self, window: Any) -> None:
        """Enfoca la tarjeta escogida y oculta el selector."""
        from core.window_manager import WindowManager
        WindowManager().focus_window(window)
        self.close()
