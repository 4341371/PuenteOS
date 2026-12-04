"""Comandos portables compartidos por CMD y shells Linux."""

from __future__ import annotations

import getpass
import os
import platform
import shlex
from itertools import islice
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Sequence

MAX_TEXT_BYTES = 256_000


@dataclass(frozen=True)
class CommandResult:
    """Resultado de analizar un built-in local."""

    handled: bool
    output: str = ""
    clear_screen: bool = False
    new_directory: Path | None = None
    close_shell: bool = False


class PortableCommands:
    """Implementa equivalentes cotidianos en Windows y Linux."""

    def __init__(self, working_dir: Path) -> None:
        self.working_dir = working_dir

    def handle(self, command: str, history: Sequence[str]) -> CommandResult:
        """Ejecuta un built-in portable, o devuelve handled=False para delegar."""
        try:
            parts = shlex.split(command, posix=os.name != "nt")
            if os.name == "nt":
                parts = [part.strip('"') for part in parts]
        except ValueError as error:
            return CommandResult(True, f"Sintaxis: {error}")
        if not parts:
            return CommandResult(True)
        name, args = parts[0].casefold(), parts[1:]
        if name in {"help", "ayuda", "?"}:
            return CommandResult(True, self.help_text())
        if name in {"cls", "clear"}:
            return CommandResult(True, clear_screen=True)
        if name == "pwd":
            return CommandResult(True, str(self.working_dir))
        if name == "cd":
            return self.change_directory(args[0] if args else str(Path.home()))
        if name in {"dir", "ls"}:
            if any(argument.startswith("-") for argument in args):
                return CommandResult(False)
            if name == "dir" and os.name == "nt" and any(argument.startswith("/") for argument in args):
                return CommandResult(False)
            return CommandResult(True, self.list_directory(args[0] if args else "."))
        if name in {"type", "cat", "more"}:
            text = self.read_text_file(args[0]) if args else f"Uso: {name} <archivo>"
            return CommandResult(True, text)
        if name == "echo":
            return CommandResult(True, " ".join(args))
        if name == "whoami":
            return CommandResult(True, getpass.getuser())
        if name in {"ver", "version"}:
            return CommandResult(True, f"puenteOS CMD 1.0 · {platform.system()} {platform.release()} · Python {platform.python_version()}")
        if name == "date":
            return CommandResult(True, datetime.now().strftime("%Y-%m-%d"))
        if name == "time":
            return CommandResult(True, datetime.now().strftime("%H:%M:%S"))
        if name in {"mkdir", "md"}:
            return CommandResult(True, self.make_directory(args[0] if args else ""))
        if name == "history":
            return CommandResult(True, "\n".join(f"{index + 1:>3}  {value}" for index, value in enumerate(history)))
        if name == "exit":
            return CommandResult(True, "Shell cerrada. Escribe otro comando y la TIA la reabrirá.", close_shell=True)
        return CommandResult(False)

    def change_directory(self, value: str) -> CommandResult:
        """Valida la ruta y la devuelve para que el shell también haga cd."""
        candidate = Path(value).expanduser()
        if not candidate.is_absolute():
            candidate = self.working_dir / candidate
        try:
            target = candidate.resolve(strict=True)
        except OSError as error:
            return CommandResult(True, f"No se puede acceder a la ruta: {error}")
        if not target.is_dir():
            return CommandResult(True, f"No es una carpeta: {target}")
        self.working_dir = target
        return CommandResult(True, str(target), new_directory=target)

    def list_directory(self, value: str) -> str:
        """Lista hasta 1500 elementos para que la interfaz no se atasque."""
        path = Path(value).expanduser()
        if not path.is_absolute():
            path = self.working_dir / path
        try:
            with os.scandir(path) as iterator:
                entries = sorted(
                    islice(iterator, 1501),
                    key=lambda item: (not item.is_dir(follow_symlinks=False), item.name.casefold()),
                )
        except OSError as error:
            return f"No se puede listar la carpeta: {error}"
        lines = [f"Contenido de {path}"]
        for entry in entries[:1500]:
            try:
                marker = "<DIR>" if entry.is_dir(follow_symlinks=False) else f"{entry.stat(follow_symlinks=False).st_size:>10} B"
            except OSError:
                marker = "<sin datos>"
            lines.append(f"{marker:>12}  {entry.name}")
        if len(entries) > 1500:
            lines.append("… listado limitado a 1500 elementos para que la TIA no imprima hasta el martes.")
        else:
            lines.append(f"{len(entries)} elemento(s) mostrados")
        return "\n".join(lines)

    def read_text_file(self, value: str) -> str:
        """Lee texto hasta 256 KB para no bloquear el hilo de UI."""
        path = Path(value).expanduser()
        if not path.is_absolute():
            path = self.working_dir / path
        try:
            with path.open("rb") as file:
                data = file.read(MAX_TEXT_BYTES + 1)
            text = data[:MAX_TEXT_BYTES].decode("utf-8", errors="replace")
            if len(data) > MAX_TEXT_BYTES:
                text += "\n… salida truncada a 256 KB para que la calva no se sobrecaliente."
            return text
        except OSError as error:
            return f"No se pudo leer el archivo: {error}"

    def make_directory(self, value: str) -> str:
        """Crea una carpeta hija sin sobrescribir ni borrar datos."""
        if not value:
            return "Uso: mkdir <carpeta>"
        try:
            (self.working_dir / value).mkdir()
            return f"Carpeta creada: {value}"
        except FileExistsError:
            return f"Ya existe: {value}"
        except OSError as error:
            return f"No se pudo crear: {error}"

    @staticmethod
    def help_text() -> str:
        """Describe comandos con nombres conocidos en ambos sistemas."""
        return (
            "Comandos portables (Windows + Linux):\n"
            "  help / ayuda / ?   muestra esta ayuda\n"
            "  cls / clear        limpia la pantalla\n"
            "  cd [ruta]          cambia carpeta · pwd muestra la actual\n"
            "  dir [ruta] / ls    lista contenido (ls -l usa el shell nativo)\n"
            "  type / cat <file>  muestra texto (máx. 256 KB)\n"
            "  echo <texto>       imprime texto\n"
            "  mkdir / md <dir>   crea una carpeta\n"
            "  whoami · date · time · ver · history · exit\n"
            "  calva · explosion · frodo · tia · puenteos\n"
            "También puedes usar comandos nativos del shell: git, python, grep, find…"
        )
