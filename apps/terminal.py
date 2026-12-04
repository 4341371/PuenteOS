"""Terminal CMD/Cajón de Guerra con comandos comunes portables."""

from __future__ import annotations

import os
import platform
import shutil
from pathlib import Path
from typing import Any

from PySide6.QtCore import QEvent, QProcess, QTimer, Qt
from PySide6.QtGui import QFont, QTextCursor
from PySide6.QtWidgets import (
    QLineEdit, QPlainTextEdit, QPushButton, QTabWidget, QVBoxLayout, QWidget,
)

from apps.base_app import AppWindow
from apps.terminal_commands import PortableCommands


MAX_OUTPUT_BLOCKS = 3000
MAX_PENDING_OUTPUT_BYTES = 1_000_000


class TerminalApp(AppWindow):
    """Abre sesiones del shell del sistema y comandos compatibles comunes."""

    def __init__(self) -> None:
        super().__init__("CMD de la TIA · Cajón de Guerra", 900, 520)
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        add_tab = QPushButton("+")
        add_tab.setToolTip("Nueva sesión; duplicar el papeleo está permitido")
        add_tab.clicked.connect(self.new_tab)
        self.tabs.setCornerWidget(add_tab, Qt.Corner.TopRightCorner)
        self.new_tab()
        self.set_app_widget(self.tabs)

    def new_tab(self) -> None:
        """Añade una sesión de shell independiente."""
        terminal = TerminalTab()
        self.tabs.addTab(terminal, f"Sesión {self.tabs.count() + 1}")
        self.tabs.setCurrentWidget(terminal)
        terminal.input.setFocus()

    def close_tab(self, index: int) -> None:
        """Cierra una sesión de forma ordenada sin afectar al equipo."""
        terminal = self.tabs.widget(index)
        if isinstance(terminal, TerminalTab):
            terminal.shutdown()
        self.tabs.removeTab(index)
        terminal.deleteLater()
        if self.tabs.count() == 0:
            self.new_tab()

    def closeEvent(self, event: Any) -> None:
        """Cierra las shells hijas antes de cerrar la ventana simulada."""
        for index in range(self.tabs.count()):
            terminal = self.tabs.widget(index)
            if isinstance(terminal, TerminalTab):
                terminal.shutdown()
        super().closeEvent(event)


class TerminalTab(QWidget):
    """Sesión persistente con built-ins portables entre Linux y Windows."""

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setUndoRedoEnabled(False)
        self.output.setMaximumBlockCount(MAX_OUTPUT_BLOCKS)
        self.output.setObjectName("terminalOutput")
        self.input = QLineEdit()
        self.input.setObjectName("terminalInput")
        self.input.setPlaceholderText("help · dir/ls · cd · cls/clear · y lo que permita el shell")
        self.input.returnPressed.connect(self.run_command)
        self.input.installEventFilter(self)
        layout.addWidget(self.output)
        layout.addWidget(self.input)

        self.history: list[str] = []
        self.history_index = 0
        self.working_dir = Path.home()
        self.commands = PortableCommands(self.working_dir)
        self._pending_output = bytearray()
        self._dropped_output = 0
        self._output_timer = QTimer(self)
        self._output_timer.setSingleShot(True)
        self._output_timer.setInterval(35)
        self._output_timer.timeout.connect(self.flush_output)

        self.process = QProcess(self)
        self.process.setWorkingDirectory(str(self.working_dir))
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.readyReadStandardOutput.connect(self.read_output)
        self.process.errorOccurred.connect(self.process_error)
        self.process.finished.connect(self.process_finished)
        self._start_shell()
        self.write_output(
            f"puenteOS CMD · {platform.system()} · Agente 141\n"
            "Escribe help para los comandos portables. La shell real también está disponible.\n"
        )

    def _start_shell(self) -> None:
        """Inicia una shell normal sin archivos de configuración adicionales."""
        if os.name == "nt":
            shell = os.environ.get("COMSPEC", "cmd.exe")
            self.process.start(shell, ["/Q", "/D"])
        else:
            shell = shutil.which("bash") or shutil.which("sh") or "/bin/sh"
            args = ["--noprofile", "--norc"] if Path(shell).name == "bash" else []
            self.process.start(shell, args)

    def run_command(self) -> None:
        """Procesa built-ins comunes o envía el comando al shell nativo."""
        command = self.input.text().strip()
        self.input.clear()
        if not command:
            return
        self.history.append(command)
        self.history_index = len(self.history)
        self.write_output(f"Mortadelo@TIA:{self._display_path()}$ {command}\n")

        result = self.commands.handle(command, self.history)
        if result.handled:
            if result.clear_screen:
                self.output.clear()
            if result.new_directory is not None:
                self.working_dir = result.new_directory
                if self.process.state() == QProcess.ProcessState.Running:
                    if os.name == "nt":
                        shell_command = f'cd /d "{self.working_dir}"\r\n'
                    else:
                        import shlex
                        shell_command = f"cd -- {shlex.quote(str(self.working_dir))}\n"
                    self.process.write(shell_command.encode(errors="replace"))
            if result.close_shell:
                self.shutdown()
            if result.output:
                self.write_output(result.output.rstrip("\n") + "\n")
            return
        special = self.handle_special(command)
        if special is not None:
            self.write_output(special.rstrip("\n") + "\n")
            return

        if self.process.state() != QProcess.ProcessState.Running:
            self._start_shell()
            if not self.process.waitForStarted(800):
                self.write_output("No se pudo iniciar el shell. La TIA perdió el formulario.\n")
                return
        newline = "\r\n" if os.name == "nt" else "\n"
        self.process.write((command + newline).encode(errors="replace"))

    @staticmethod
    def handle_special(command: str) -> str | None:
        """Responde comandos humorísticos propios de puenteOS."""
        values = {
            "calva": "Brillo 98% | Pelo 0.0mm | Temperatura 36.5°C",
            "explosion": "💥 ¡PUM! (solo ha explotado el prompt)",
            "frodo": "¡¡FRODO ESTÁ AQUÍ!!",
            "tia": "La TIA no está. (O sí. Mejor no preguntes.)",
            "puenteos": "puenteOS 1.0 · Edición Caída en la Sopa",
        }
        return values.get(command.casefold())

    def _display_path(self) -> str:
        """Compacta el directorio actual en el prompt."""
        try:
            return "~" + str(self.working_dir.relative_to(Path.home()))
        except ValueError:
            return str(self.working_dir)

    def write_output(self, text: str) -> None:
        """Añade texto acotado al visor sin reconstruir el documento."""
        if not text:
            return
        cursor = self.output.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(text)
        self.output.setTextCursor(cursor)
        self.output.ensureCursorVisible()

    def read_output(self) -> None:
        """Agrupa fragmentos de salida para reducir repintados."""
        data = bytes(self.process.readAllStandardOutput())
        available = MAX_PENDING_OUTPUT_BYTES - len(self._pending_output)
        self._pending_output.extend(data[:available])
        self._dropped_output += max(0, len(data) - available)
        if not self._output_timer.isActive():
            self._output_timer.start()

    def flush_output(self) -> None:
        """Decodifica y aplica el lote acumulado de salida del proceso."""
        if self._pending_output:
            data = bytes(self._pending_output)
            self._pending_output.clear()
            self.write_output(data.decode(errors="replace"))
        if self._dropped_output:
            self.write_output(
                f"\n… {self._dropped_output:,} bytes omitidos para mantener la terminal ágil.\n"
            )
            self._dropped_output = 0

    def process_error(self, error: QProcess.ProcessError) -> None:
        """Presenta errores del shell en el propio terminal."""
        if error == QProcess.ProcessError.FailedToStart:
            self.write_output("No se pudo iniciar el shell. Comprueba su instalación.\n")

    def process_finished(self, exit_code: int, exit_status: QProcess.ExitStatus) -> None:
        """Informa del cierre del shell sin cerrar la ventana."""
        self.flush_output()
        if exit_status == QProcess.ExitStatus.CrashExit:
            self.write_output(f"Shell terminado inesperadamente (código {exit_code}).\n")

    def shutdown(self) -> None:
        """Pide al proceso shell que termine limpiamente."""
        self._output_timer.stop()
        self.flush_output()
        if self.process.state() == QProcess.ProcessState.Starting:
            self.process.waitForStarted(1000)
        if self.process.state() == QProcess.ProcessState.Running:
            command = "exit\r\n" if os.name == "nt" else "exit\n"
            self.process.write(command.encode())
            self.process.closeWriteChannel()
            self.process.waitForFinished(1200)

    def eventFilter(self, watched: Any, event: Any) -> bool:
        """Atajos de historial y limpieza sin robar teclas al campo."""
        if watched is self.input and event.type() == QEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Up and self.history:
                self.history_index = max(0, self.history_index - 1)
                self.input.setText(self.history[self.history_index])
                return True
            if event.key() == Qt.Key.Key_Down and self.history:
                self.history_index = min(len(self.history), self.history_index + 1)
                self.input.setText(self.history[self.history_index] if self.history_index < len(self.history) else "")
                return True
            if event.key() == Qt.Key.Key_L and event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                self.output.clear()
                return True
            if event.key() in {Qt.Key.Key_Plus, Qt.Key.Key_Equal} and event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                font = self.output.font()
                font.setPointSize(min(28, font.pointSize() + 1))
                self.output.setFont(font)
                return True
            if event.key() == Qt.Key.Key_Minus and event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                font = self.output.font()
                font.setPointSize(max(7, font.pointSize() - 1))
                self.output.setFont(font)
                return True
        return super().eventFilter(watched, event)
