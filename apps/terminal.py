"""Terminal real con comandos interceptados de puenteOS."""

from __future__ import annotations

import os
import platform

from PySide6.QtCore import QProcess, Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QLineEdit, QPlainTextEdit, QTabWidget, QVBoxLayout, QWidget,
)

from apps.base_app import AppWindow


class TerminalApp(AppWindow):
    """Ejecuta una shell real en una o varias pestañas."""

    def __init__(self) -> None:
        super().__init__("Cajón de Guerra", 900, 520)
        tabs = QTabWidget()
        for _ in range(1):
            tabs.addTab(TerminalTab(), "Mortadelo")
        self.set_app_widget(tabs)


class TerminalTab(QWidget):
    """Pestaña independiente con historial y proceso de shell."""

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setObjectName("terminalOutput")
        self.input = QLineEdit()
        self.input.setObjectName("terminalInput")
        self.input.returnPressed.connect(self.run_command)
        layout.addWidget(self.output)
        layout.addWidget(self.input)

        self.history: list[str] = []
        self.history_index = 0
        self.process = QProcess(self)
        self.process.readyReadStandardOutput.connect(self.read_output)
        self.process.readyReadStandardError.connect(self.read_error)
        shell = "/bin/bash" if platform.system() != "Windows" else "cmd.exe"
        self.process.start(shell)

    def run_command(self) -> None:
        """Intercambia comandos especiales y envía el resto a la shell."""
        command = self.input.text().strip()
        self.input.clear()
        if not command:
            return
        self.history.append(command)
        self.history_index = len(self.history)
        special = self.handle_special(command)
        if special:
            self.output.appendPlainText("Mortadelo@TIA:~$ " + command)
            self.output.appendPlainText(special)
            return
        self.output.appendPlainText("Mortadelo@TIA:~$ " + command)
        if platform.system() == "Windows":
            data = (command + "\r\n").encode()
        else:
            data = (command + "\n").encode()
        self.process.write(data)

    def handle_special(self, command: str) -> str:
        """Devuelve respuestas locales para comandos humorísticos."""
        values = {
            "calva": "Brillo 98% | Pelo 0.0mm | Temperatura 36.5°C",
            "explosion": "💥 ¡PUM! (solo ha explotado el prompt)",
            "frodo": "¡¡FRODO ESTÁ AQUÍ!!",
            "tia": "La TIA no está. (O sí. Mejor no preguntes.)",
            "puenteos": "puenteOS 1.0 · Edición Caída en la Sopa",
            "ayuda": "calva, explosion, frodo, tia, puenteos, ayuda + comandos reales",
        }
        return values.get(command.lower(), "")

    def read_output(self) -> None:
        """Añade salida estándar al visor."""
        data = bytes(self.process.readAllStandardOutput()).decode(errors="replace")
        self.output.moveCursor(self.output.textCursor().End)
        self.output.insertPlainText(data)

    def read_error(self) -> None:
        """Añade errores al visor."""
        data = bytes(self.process.readAllStandardError()).decode(errors="replace")
        self.output.moveCursor(self.output.textCursor().End)
        self.output.insertPlainText(data)

    def keyPressEvent(self, event: object) -> None:
        """Permite navegar el historial con las flechas."""
        key = getattr(event, "key", lambda: None)()
        if key == Qt.Key.Key_Up and self.history:
            self.history_index = max(0, self.history_index - 1)
            self.input.setText(self.history[self.history_index])
        elif key == Qt.Key.Key_Down and self.history:
            self.history_index = min(len(self.history), self.history_index + 1)
            if self.history_index == len(self.history):
                self.input.clear()
            else:
                self.input.setText(self.history[self.history_index])
        else:
            super().keyPressEvent(event)
