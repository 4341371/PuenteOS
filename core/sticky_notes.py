"""Notas adhesivas flotantes con guardado local."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QPoint, QSettings, Qt
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPlainTextEdit, QToolButton, QVBoxLayout, QWidget,
)


class StickyNote(QFrame):
    """Nota amarilla arrastrable que recuerda su contenido en QSettings."""

    def __init__(self, desktop: QWidget, note_id: int) -> None:
        super().__init__(desktop)
        self.desktop = desktop
        self.note_id = note_id
        self.settings = QSettings("puenteOS", "MortadeloSins")
        self.setObjectName("stickyNote")
        self.setFixedSize(270, 230)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        titlebar = QFrame()
        titlebar.setObjectName("stickyNoteTitle")
        title_layout = QHBoxLayout(titlebar)
        title_layout.setContentsMargins(8, 3, 5, 3)
        title_layout.addWidget(QLabel("Nota de la TIA · no clasificada"))
        title_layout.addStretch()
        close_button = QToolButton(text="×")
        close_button.setFixedSize(24, 24)
        close_button.clicked.connect(self.close)
        title_layout.addWidget(close_button)
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText("Apunta algo antes de que explote…")
        self.editor.setPlainText(self.settings.value(f"sticky_notes/{note_id}", ""))
        self.editor.textChanged.connect(self.save_text)
        layout.addWidget(titlebar)
        layout.addWidget(self.editor)
        self._drag_global: QPoint | None = None
        titlebar.mousePressEvent = self.drag_start
        titlebar.mouseMoveEvent = self.drag_move
        self.move(40 + (note_id % 4) * 28, 40 + (note_id % 5) * 24)

    def save_text(self) -> None:
        """Guarda el texto sin enviar nada fuera de la aplicación."""
        self.settings.setValue(f"sticky_notes/{self.note_id}", self.editor.toPlainText())

    def drag_start(self, event: Any) -> None:
        """Guarda la posición inicial del arrastre."""
        self._drag_global = event.globalPosition().toPoint()

    def drag_move(self, event: Any) -> None:
        """Mueve la nota junto con su barra de título."""
        if self._drag_global is None or not event.buttons() & Qt.MouseButton.LeftButton:
            return
        point = event.globalPosition().toPoint()
        self.move(self.pos() + point - self._drag_global)
        self._drag_global = point
