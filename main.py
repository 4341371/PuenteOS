"""Punto de entrada de puenteOS."""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import QApplication

from ui.boot_screen import BootScreen


def main() -> int:
    """Inicializa QApplication, carga recursos y muestra la pantalla de arranque."""
    app = QApplication(sys.argv)
    app.setApplicationName("puenteOS")
    app.setOrganizationName("MortadeloSins")

    base = Path(__file__).resolve().parent
    font = base / "assets" / "fonts" / "Bangers-Regular.ttf"
    if font.exists():
        QFontDatabase.addApplicationFont(str(font))

    qss = base / "assets" / "qss" / "global.qss"
    if qss.exists():
        app.setStyleSheet(qss.read_text(encoding="utf-8"))

    screen = BootScreen()
    screen.showFullScreen()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
