"""Diario de Mortadelo con editor de texto básico."""

from __future__ import annotations

from PySide6.QtCore import QSettings
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QFileDialog, QPlainTextEdit, QTextEdit, QToolBar,
)

from apps.base_app import AppWindow


class TextEditorApp(AppWindow):
    """Editor con pestañas futuras y acciones de archivo."""

    def __init__(self) -> None:
        super().__init__("Diario de Mortadelo", 820, 560)
        toolbar = QToolBar()
        toolbar.addAction("Nuevo", self.new_file)
        toolbar.addAction("Abrir", self.open_file)
        toolbar.addAction("Guardar", self.save_file)
        toolbar.addAction("Guardar como", self.save_as)
        self.editor = QPlainTextEdit()
        self.editor.setObjectName("textEditor")
        self.path: str | None = None
        self.content_layout.insertWidget(0, toolbar)
        self.set_app_widget(self.editor)

    def new_file(self) -> None:
        """Vacía el editor y olvida la ruta anterior."""
        self.editor.clear()
        self.path = None

    def open_file(self) -> None:
        """Abre un archivo de texto seleccionado."""
        path, _ = QFileDialog.getOpenFileName(self, "Abrir", "")
        if path:
            try:
                self.editor.setPlainText(open(path, "r", encoding="utf-8").read())
                self.path = path
                settings = QSettings("puenteOS", "MortadeloSins")
                recent = settings.value("recent_files/text_editor", [], type=list)
                settings.setValue("recent_files/text_editor", [path, *(item for item in recent if item != path)][:8])
            except (OSError, UnicodeDecodeError):
                pass

    def save_file(self) -> None:
        """Guarda sobre la ruta actual o pregunta por una nueva."""
        if self.path:
            open(self.path, "w", encoding="utf-8").write(self.editor.toPlainText())
        else:
            self.save_as()

    def save_as(self) -> None:
        """Guarda mediante diálogo de selección."""
        path, _ = QFileDialog.getSaveFileName(self, "Guardar como", "mortadelo.txt")
        if path:
            open(path, "w", encoding="utf-8").write(self.editor.toPlainText())
            self.path = path
