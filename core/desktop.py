"""Widget principal del escritorio de puenteOS."""

from __future__ import annotations

import random
from pathlib import Path

from PySide6.QtCore import QEvent, QPoint, QPropertyAnimation, QRect, QSize, Qt, QTimer
from PySide6.QtGui import QContextMenuEvent
from PySide6.QtWidgets import (
    QLabel, QMenu, QStyle, QToolButton, QWidget,
)

from core.taskbar import Taskbar
from core.window_manager import WindowManager
from core.wallpaper import paint_desktop_wallpaper


class Desktop(QWidget):
    """Escritorio con iconos, lanzadores y efectos visuales."""

    APPS = (
        ("Papelera", "trash", "🗑"), ("Mi Calva", "calva", "◉"),
        ("Cajón de Dinamita", "explorer", "📁"),
        ("Mapa de la TIA", "image_viewer", "🗺"),
        ("Diario", "text_editor", "📒"), ("Frodo.exe", "frodo", "👀"),
        ("Cajón de Guerra", "terminal", ">_"),
        ("Calculadora", "calculator", "1+1"),
        ("Cajón de Pintura", "paint", "🎨"),
        ("Equipo", "explorer", "▣"),
        ("Panel de control", "control_panel", "⚙"),
        ("Administrador de tareas", "task_manager", "▤"),
    )
    ICONS = (
        QStyle.StandardPixmap.SP_TrashIcon,
        QStyle.StandardPixmap.SP_ComputerIcon,
        QStyle.StandardPixmap.SP_DirIcon,
        QStyle.StandardPixmap.SP_FileDialogContentsView,
        QStyle.StandardPixmap.SP_FileIcon,
        QStyle.StandardPixmap.SP_MessageBoxQuestion,
        QStyle.StandardPixmap.SP_ComputerIcon,
        QStyle.StandardPixmap.SP_ComputerIcon,
        QStyle.StandardPixmap.SP_FileDialogDetailedView,
        QStyle.StandardPixmap.SP_ComputerIcon,
        QStyle.StandardPixmap.SP_ComputerIcon,
        QStyle.StandardPixmap.SP_ComputerIcon,
    )

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("desktop")
        self.window_manager = WindowManager()
        self.window_manager.set_desktop(self)
        self.icons: list[QToolButton] = []
        self.drag_position: QPoint | None = None
        self.taskbar = Taskbar(self)
        self.start_menu: QWidget | None = None
        self.notifications_panel: QWidget | None = None
        self._peeked_windows: list[QWidget] = []
        self._switch_index = -1
        self._switcher: QWidget | None = None
        self._window_preview: QWidget | None = None
        self._preview_hide_timer = QTimer(self)
        self._preview_hide_timer.setSingleShot(True)
        self._preview_hide_timer.timeout.connect(self.hide_window_preview)
        self.sticky_notes: list[QWidget] = []
        self.build_icons()
        self.taskbar.reposition()
        self.restore_sticky_notes()
        from core.shortcuts import DesktopShortcuts
        self.shortcuts = DesktopShortcuts(self)
        self.shortcuts.register(self)

        explosion_timer = QTimer(self)
        explosion_timer.timeout.connect(self.random_explosion)
        explosion_timer.start(random.randint(30000, 60000))

    def build_icons(self) -> None:
        """Construye los iconos del escritorio en una cuadrícula."""
        for index, (title, app_id, text) in enumerate(self.APPS):
            button = QToolButton(self)
            button.setText(title)
            button.setToolTip(title)
            button.setObjectName("desktopIcon")
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            button.setIcon(self.style().standardIcon(self.ICONS[index]))
            button.setIconSize(QSize(40, 40))
            button.setFixedSize(116, 82)
            button.setAutoRaise(True)
            row, column = index % 7, index // 7
            button.move(8 + column * 122, 14 + row * 84)
            button.mouseDoubleClickEvent = lambda event, aid=app_id: self.open_app(aid)
            button.setProperty("appId", app_id)
            self.icons.append(button)

    def paintEvent(self, event: object) -> None:
        """Delega el wallpaper del escritorio en el pintor especializado."""
        paint_desktop_wallpaper(self)

    def open_app(self, app_id: str, *, new_instance: bool = False) -> None:
        """Abre una aplicación a través del gestor central."""
        if app_id == "trash":
            app_id = "explorer"
        window = self.window_manager.open_app(app_id, new_instance=new_instance)
        if window is not None:
            title = getattr(window, "title_label", None)
            title_text = title.text() if title else app_id
            self.taskbar.add_app_button(app_id, title_text)
            window.destroyed.connect(self.taskbar.refresh_groups)
            if hasattr(window, "closed"):
                window.closed.connect(self.taskbar.refresh_groups)

    def peek_windows(self, enabled: bool) -> None:
        """Minimiza temporalmente las ventanas al pasar por Mostrar escritorio."""
        if enabled:
            if not self._peeked_windows:
                self._peeked_windows = [window for window in self.window_manager.active_windows()
                                        if window.isVisible() and not getattr(window, "_sim_minimized", False)]
                for window in self._peeked_windows:
                    if hasattr(window, "minimize_simulated"):
                        window.minimize_simulated()
                    else:
                        window.showMinimized()
        else:
            for window in self._peeked_windows:
                if window is not None:
                    if hasattr(window, "restore_simulated"):
                        window.restore_simulated()
                    else:
                        window.showNormal()
            self._peeked_windows.clear()

    def toggle_show_desktop(self) -> None:
        """Alterna entre mostrar y restaurar las ventanas minimizadas."""
        self.peek_windows(not bool(self._peeked_windows))

    def show_window_preview(self, app_id: str, anchor: QWidget) -> None:
        """Muestra miniaturas flotantes para el grupo de una aplicación."""
        from core.window_previews import WindowPreviewPopup
        windows = self.window_manager.windows_for_app(app_id)
        if not windows:
            return
        self._preview_hide_timer.stop()
        if self._window_preview is not None:
            self._window_preview.close()
        popup = WindowPreviewPopup(self, app_id, windows)
        self._window_preview = popup
        point = anchor.mapTo(self, QPoint(0, 0))
        x = min(max(4, point.x()), max(4, self.width() - popup.width() - 4))
        y = max(4, self.height() - popup.height() - 52)
        popup.move(x, y)
        popup.show()
        popup.raise_()

    def schedule_hide_preview(self) -> None:
        """Retrasa el cierre para poder mover el puntero al panel de miniaturas."""
        self._preview_hide_timer.start(250)

    def hide_window_preview(self) -> None:
        """Oculta la vista previa de la barra."""
        if self._window_preview is not None:
            self._window_preview.close()
            self._window_preview = None

    def show_window_switcher(self) -> None:
        """Alterna ventanas con tarjetas de vista previa tipo Flip 3D."""
        windows = self.window_manager.active_windows()
        if not windows:
            return
        from core.window_switcher import WindowSwitcher
        self._switch_index = (self._switch_index + 1) % len(windows)
        if self._switcher is not None:
            self._switcher.close()
        self._switcher = WindowSwitcher(self, windows, self._switch_index)
        self._switcher.move(
            max(0, (self.width() - self._switcher.width()) // 2),
            max(0, (self.height() - self._switcher.height()) // 2),
        )
        self._switcher.show()
        self._switcher.raise_()
        self.window_manager.focus_window(windows[self._switch_index])
        QTimer.singleShot(1100, self._switcher.close)

    def show_run_dialog(self) -> None:
        """Abre una aplicación puenteOS por nombre, sin ejecutar comandos del SO."""
        from PySide6.QtWidgets import QInputDialog
        names = {
            "explorador": "explorer", "explorer": "explorer",
            "terminal": "terminal", "diario": "text_editor",
            "calculadora": "calculator", "calva": "calva",
            "frodo": "frodo", "pintura": "paint",
            "ajustes": "settings", "task manager": "task_manager",
            "administrador de tareas": "task_manager",
            "panel de control": "control_panel",
        }
        text, accepted = QInputDialog.getText(
            self, "Ejecutar (sin invocar a la shell)",
            "Nombre de una app puenteOS:",
        )
        if accepted and text.strip().casefold() in names:
            self.open_app(names[text.strip().casefold()])

    def new_sticky_note(self) -> None:
        """Crea una nota adhesiva con persistencia local."""
        from PySide6.QtCore import QSettings
        from core.sticky_notes import StickyNote
        settings = QSettings("puenteOS", "MortadeloSins")
        note_id = int(settings.value("sticky_notes/next_id", 0))
        settings.setValue("sticky_notes/next_id", note_id + 1)
        note = StickyNote(self, note_id)
        self.sticky_notes.append(note)
        note.show()
        note.raise_()

    def restore_sticky_notes(self) -> None:
        """Restaura notas guardadas; los recordatorios sobreviven al reinicio simulado."""
        from PySide6.QtCore import QSettings
        from core.sticky_notes import StickyNote
        settings = QSettings("puenteOS", "MortadeloSins")
        count = int(settings.value("sticky_notes/next_id", 0))
        for note_id in range(count):
            if settings.contains(f"sticky_notes/{note_id}"):
                note = StickyNote(self, note_id)
                self.sticky_notes.append(note)
                note.show()

    def toggle_start_menu(self) -> None:
        """Muestra o oculta el menú de inicio."""
        if self.start_menu is None:
            from core.start_menu import StartMenu
            self.start_menu = StartMenu(self)
        if self.start_menu.isVisible():
            self.start_menu.hide()
        else:
            self.start_menu.reposition()
            self.start_menu.show()
            self.start_menu.raise_()

    def toggle_notifications(self) -> None:
        """Muestra o oculta el centro de notificaciones."""
        if self.notifications_panel is None:
            from core.notifications import NotificationsPanel
            self.notifications_panel = NotificationsPanel(self)
        if self.notifications_panel.isVisible():
            self.notifications_panel.hide()
        else:
            self.notifications_panel.show()

    def random_explosion(self) -> None:
        """Crea una explosión visual temporal en una posición aleatoria."""
        label = QLabel("💥", self)
        label.setStyleSheet("font-size: 32px;")
        label.adjustSize()
        label.move(random.randint(100, max(100, self.width() - 100)),
                  random.randint(100, max(100, self.height() - 150)))
        label.show()
        animation = QPropertyAnimation(label, b"geometry")
        animation.setDuration(500)
        rect = label.geometry()
        animation.setStartValue(rect)
        animation.setEndValue(QRect(rect.x() - 30, rect.y() - 30, rect.width() + 60, rect.height() + 60))
        animation.finished.connect(label.deleteLater)
        animation.start()
        self._explosion_anim = animation

    def resizeEvent(self, event: QEvent) -> None:
        """Recoloca controles flotantes al cambiar el tamaño."""
        super().resizeEvent(event)
        self.taskbar.reposition()
        if self.start_menu is not None:
            self.start_menu.reposition()

    def contextMenuEvent(self, event: QContextMenuEvent) -> None:
        """Muestra el menú contextual del escritorio."""
        menu = QMenu(self)
        menu.addAction("Nueva carpeta", lambda: (Path.home() / "Nueva carpeta TIA").mkdir(exist_ok=True))
        menu.addAction("Nuevo archivo de texto", lambda: (Path.home() / "Nota Mortadelo.txt").touch(exist_ok=True))
        menu.addAction("Nueva nota adhesiva", self.new_sticky_note)
        menu.addAction("Actualizar", self.update)
        menu.addAction("Configuración de pantalla", lambda: self.open_app("settings"))
        menu.exec(event.globalPos())
