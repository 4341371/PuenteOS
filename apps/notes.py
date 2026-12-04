"""Bloque sencillo de notas."""

from __future__ import annotations

from PySide6.QtWidgets import QFileDialog, QTextEdit

from apps.base_app import AppWindow


class NotesApp(AppWindow):
    """Notas rápidas con guardado de texto."""

    def __init__(self) -> None:
        super().__init__("Notas de la vergüenza", 600, 420)
        self.editor = QTextEdit()
        self.set_app_widget(self.editor)

    def closeEvent(self, event: object) -> None:
        """Permite guardar antes de cerrar desde teclado o botón."""
        path, _ = QFileDialog.getSaveFileName(self, "Guardar nota", "nota.txt")
        if path:
            open(path, "w", encoding="utf-8").write(self.editor.toPlainText())
        super().closeEvent(event)
