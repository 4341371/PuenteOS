"""Registro de atajos globales de puenteOS."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QApplication, QInputDialog, QMessageBox, QWidget


class DesktopShortcuts:
    """Instala atajos que dependen del escritorio activo."""

    def __init__(self, desktop: QWidget) -> None:
        self.desktop = desktop

    def register(self, parent: QWidget) -> None:
        """Registra atajos de escritorio y gestos de puenteOS."""
        self._add(parent, "F11", self.toggle_fullscreen)
        self._add(parent, "Alt+F4", QApplication.quit)
        self._add(parent, "Ctrl+Escape", self.desktop.toggle_start_menu)
        self._add(parent, "Ctrl+Alt+Delete", self.show_bsod)
        self._add(parent, "Alt+Tab", self.desktop.show_window_switcher)
        self._add(parent, "Alt+`", self.cascade_windows)
        self._add(parent, "Meta+R", self.desktop.show_run_dialog)
        self._add(parent, "Ctrl+Shift+E", lambda: self.desktop.open_app("explorer"))
        self._add(parent, "Ctrl+Shift+T", lambda: self.desktop.open_app("terminal"))
        self._add(parent, "Ctrl+Shift+Escape", lambda: self.desktop.open_app("task_manager"))
        self._add(parent, "Ctrl+Shift+N", self.open_browser)
        self._add(parent, "Ctrl+Shift+L", self.lock_screen)
        self._add(parent, "Ctrl+Shift+P", self.shutdown_simulation)
        self._add(parent, "Ctrl+Q", self.focus_start_search)

    def _add(self, parent: QWidget, sequence: str,
             callback: Callable[[], None]) -> QAction:
        action = QAction(parent)
        action.setShortcut(QKeySequence(sequence))
        action.setShortcutContext(Qt.ShortcutContext.ApplicationShortcut)
        action.triggered.connect(callback)
        parent.addAction(action)
        return action

    def toggle_fullscreen(self) -> None:
        """Alterna fullscreen y restaura una ventana normal."""
        if self.desktop.isFullScreen():
            self.desktop.showNormal()
        else:
            self.desktop.showFullScreen()

    def show_bsod(self) -> None:
        """Abre la animación visual del BSOD."""
        from ui.blue_screen import BlueScreen
        self.bsod = BlueScreen()
        self.bsod.showFullScreen()

    def cascade_windows(self) -> None:
        """Acomoda las ventanas como papeles que Mortadelo no archivó."""
        self.desktop.window_manager.cascade()

    def open_browser(self) -> None:
        """Abre el navegador predeterminado del sistema."""
        QDesktopServices.openUrl(QUrl("https://example.com"))

    def lock_screen(self) -> None:
        """Vuelve a la pantalla de bloqueo simulada."""
        from ui.lock_screen import LockScreen
        self.desktop.hide()
        self.lock = LockScreen()
        self.lock.showFullScreen()

    def shutdown_simulation(self) -> None:
        """Solicita confirmación antes de cerrar solo puenteOS."""
        answer = QMessageBox.question(
            self.desktop, "Apagar simulación",
            "¿Cerrar puenteOS? Tu PC seguirá encendido, por orden de la TIA.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            from ui.shutdown_screen import ShutdownScreen
            self.shutdown = ShutdownScreen()
            self.shutdown.showFullScreen()

    def focus_start_search(self) -> None:
        """Abre Inicio y pone el cursor en la búsqueda."""
        if self.desktop.start_menu is None or not self.desktop.start_menu.isVisible():
            self.desktop.toggle_start_menu()
        if self.desktop.start_menu is not None:
            self.desktop.start_menu.search.setFocus()
