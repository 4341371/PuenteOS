"""Gestor central de ventanas de puenteOS."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QWidget


class WindowManager:
    """Crea y organiza instancias de aplicaciones sin singleton excesivo."""

    _instance: "WindowManager | None" = None

    def __new__(cls) -> "WindowManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._windows = {}
            cls._instance._desktop = None
        return cls._instance

    def set_desktop(self, desktop: QWidget) -> None:
        """Registra el escritorio anfitrión de todas las ventanas simuladas."""
        self._desktop = desktop

    def open_app(self, app_id: str, *, new_instance: bool = False,
                 **kwargs: Any) -> Any:
        """Abre una aplicación registrada o devuelve su instancia activa."""
        app_windows = self.windows_for_app(app_id)
        if app_windows and not new_instance:
            window = app_windows[-1]
            self.focus_window(window)
            return window

        factory = self._factories().get(app_id)
        if factory is None:
            return None
        window = factory(**kwargs)
        desktop = self._desktop
        if desktop is not None:
            window.setParent(
                desktop,
                Qt.WindowType.SubWindow | Qt.WindowType.FramelessWindowHint,
            )
            window.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        key = app_id if not app_windows else f"{app_id}#{len(app_windows) + 1}"
        while key in self._windows:
            key = f"{app_id}#{len(self._windows) + 1}"
        window._puente_app_id = app_id
        window._puente_window_key = key
        self._windows[key] = window
        window.destroyed.connect(lambda _=None, item_key=key: self._windows.pop(item_key, None))
        if hasattr(window, "closed"):
            window.closed.connect(lambda item_key=key: self._windows.pop(item_key, None))
        if desktop is not None:
            area = desktop.rect().adjusted(12, 12, -12, -60)
            width = min(window.width(), max(240, area.width()))
            height = min(window.height(), max(180, area.height()))
            window.resize(width, height)
            x = area.x() + max(0, (area.width() - width) // 2)
            y = area.y() + max(0, (area.height() - height) // 2)
            window.move(x, y)
        else:
            screen = QApplication.primaryScreen()
            if screen is not None:
                available = screen.availableGeometry()
                width = min(window.width(), max(320, available.width() - 40))
                height = min(window.height(), max(260, available.height() - 72))
                window.resize(width, height)
                x = max(0, (available.width() - width) // 2)
                y = max(0, (available.height() - height - 48) // 2)
                window.move(x, y)
        window.show()
        window.raise_()
        if desktop is not None and hasattr(desktop, "taskbar"):
            desktop.taskbar.raise_()
        return window

    def close_app(self, app_id: str) -> None:
        """Cierra una aplicación por su identificador."""
        for window in self.windows_for_app(app_id):
            window.close()

    def minimize_app(self, app_id: str) -> None:
        """Minimiza una aplicación."""
        for window in self.windows_for_app(app_id):
            if hasattr(window, "minimize_simulated"):
                window.minimize_simulated()
            else:
                window.showMinimized()

    def maximize_app(self, app_id: str) -> None:
        """Alterna el estado maximizado de una aplicación."""
        windows = self.windows_for_app(app_id)
        if not windows:
            return
        window = windows[-1]
        if hasattr(window, "toggle_maximize"):
            window.toggle_maximize()
        elif window.isMaximized():
            window.showNormal()
        else:
            window.showMaximized()

    def focus_app(self, app_id: str) -> None:
        """Da foco a una ventana existente."""
        windows = self.windows_for_app(app_id)
        if windows:
            self.focus_window(windows[-1])

    @staticmethod
    def focus_window(window: Any) -> None:
        """Restaura y enfoca una ventana concreta."""
        if hasattr(window, "restore_simulated"):
            window.restore_simulated()
        elif window.isMinimized():
            window.showNormal()
        window.raise_()
        window.activateWindow()
        desktop = getattr(window, "parentWidget", lambda: None)()
        if desktop is not None and hasattr(desktop, "taskbar"):
            desktop.taskbar.raise_()

    def windows_for_app(self, app_id: str) -> list[Any]:
        """Devuelve las ventanas abiertas de una aplicación, en orden de alta."""
        return [window for window in self._windows.values()
                if getattr(window, "_puente_app_id", None) == app_id]

    def minimize_others(self, active: Any) -> None:
        """Minimiza el resto de ventanas como Aero Shake."""
        for window in self.active_windows():
            if window is not active:
                if hasattr(window, "minimize_simulated"):
                    window.minimize_simulated()
                else:
                    window.showMinimized()

    def cascade(self) -> None:
        """Acomoda las ventanas en cascada diagonal."""
        desktop = self._desktop
        if desktop is None:
            return
        area = desktop.rect().adjusted(20, 20, -20, -68)
        offset = 0
        for window in self.active_windows():
            if getattr(window, "_is_maximized", False) or getattr(window, "_snap_kind", None):
                window.setGeometry(window._normal_geometry)
                window._is_maximized = False
                window._snap_kind = None
            elif hasattr(window, "restore_simulated"):
                window.restore_simulated()
            else:
                window.showNormal()
            window.resize(min(window.width(), area.width() - 80),
                          min(window.height(), area.height() - 80))
            window.move(area.x() + offset, area.y() + offset)
            window.raise_()
            offset = (offset + 34) % max(35, min(area.width(), area.height()) // 3)

    def active_windows(self) -> list[Any]:
        """Devuelve las ventanas abiertas actuales."""
        return list(self._windows.values())

    def close_all(self) -> None:
        """Cierra todas las aplicaciones gestionadas."""
        for window in list(self._windows.values()):
            window.close()

    @staticmethod
    def _factories() -> dict[str, Any]:
        """Construye el registro perezoso para evitar ciclos de importación."""
        from apps.calculator import CalculatorApp
        from apps.calva import CalvaApp
        from apps.control_panel import (
            ControlPanelApp, DeviceManagerApp, EventViewerApp, SystemPropertiesApp,
        )
        from apps.desktop_tools import (
            CharacterMapApp, OnScreenKeyboardApp, ScreenMagnifierApp, SnippingToolApp,
        )
        from apps.explorer import ExplorerApp
        from apps.frodo import FrodoApp
        from apps.image_viewer import ImageViewerApp
        from apps.media_player import MediaPlayerApp
        from apps.notes import NotesApp
        from apps.paint import PaintApp
        from apps.settings import SettingsApp
        from apps.terminal import TerminalApp
        from apps.task_manager import TaskManagerApp
        from apps.text_editor import TextEditorApp

        return {
            "calculator": CalculatorApp,
            "calva": CalvaApp,
            "character_map": CharacterMapApp,
            "control_panel": ControlPanelApp,
            "device_manager": DeviceManagerApp,
            "event_viewer": EventViewerApp,
            "explorer": ExplorerApp,
            "frodo": FrodoApp,
            "image_viewer": ImageViewerApp,
            "media_player": MediaPlayerApp,
            "magnifier": ScreenMagnifierApp,
            "notes": NotesApp,
            "onscreen_keyboard": OnScreenKeyboardApp,
            "paint": PaintApp,
            "snipping_tool": SnippingToolApp,
            "settings": SettingsApp,
            "terminal": TerminalApp,
            "task_manager": TaskManagerApp,
            "system_properties": SystemPropertiesApp,
            "text_editor": TextEditorApp,
        }
