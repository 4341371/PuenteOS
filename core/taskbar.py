"""Barra de tareas de puenteOS."""

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, QSize, QTimer, QRect
from PySide6.QtGui import QColor, QContextMenuEvent, QDesktopServices, QFont, QIcon, QPainter, QPixmap, QRadialGradient
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QMenu, QStyle, QToolButton, QWidget
from PySide6.QtCore import QSettings, QUrl


class TaskbarAppButton(QToolButton):
    """Botón agrupado con miniaturas al pasar y Jump List al pulsar derecho."""

    def __init__(self, desktop: QWidget, app_id: str) -> None:
        super().__init__()
        self.desktop = desktop
        self.app_id = app_id
        self.setMouseTracking(True)
        self.hover_timer = QTimer(self)
        self.hover_timer.setSingleShot(True)
        self.hover_timer.setInterval(350)
        self.hover_timer.timeout.connect(self.show_preview)

    def show_preview(self) -> None:
        """Solicita miniaturas cuando el puntero permanece sobre el botón."""
        self.desktop.show_window_preview(self.app_id, self)

    def enterEvent(self, event: object) -> None:
        self.hover_timer.start()
        super().enterEvent(event)

    def leaveEvent(self, event: object) -> None:
        self.hover_timer.stop()
        self.desktop.schedule_hide_preview()
        super().leaveEvent(event)

    def contextMenuEvent(self, event: QContextMenuEvent) -> None:
        """Muestra tareas y documentos recientes del grupo."""
        manager = self.desktop.window_manager
        windows = manager.windows_for_app(self.app_id)
        menu = QMenu(self)
        menu.addSection("Recientes")
        recent = QSettings("puenteOS", "MortadeloSins").value(
            f"recent_files/{self.app_id}", [], type=list
        )
        if recent:
            for path in recent[:8]:
                menu.addAction(str(path), lambda _, value=str(path):
                               QDesktopServices.openUrl(QUrl.fromLocalFile(value)))
        else:
            empty = menu.addAction("Todavía no hay sospechosos recientes")
            empty.setEnabled(False)
        menu.addSection("Tareas")
        menu.addAction("Abrir", lambda: self.desktop.open_app(self.app_id))
        if self.app_id in {"explorer", "text_editor", "notes"}:
            menu.addAction("Nueva ventana", lambda: self.desktop.open_app(
                self.app_id, new_instance=True
            ))
        for index, window in enumerate(windows, start=1):
            title_label = getattr(window, "title_label", None)
            title = title_label.text() if title_label else self.app_id
            menu.addAction(f"Ventana {index}: {title}",
                           lambda _, target=window: manager.focus_window(target))
        if windows:
            menu.addSeparator()
            menu.addAction("Cerrar todas", lambda: manager.close_app(self.app_id))
        menu.exec(event.globalPos())

    def paintEvent(self, event: object) -> None:
        """Pinta barra de progreso y distintivo encima del icono nativo."""
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        progress = int(self.property("progress") or 0)
        if progress > 0:
            track = QRect(5, self.height() - 5, self.width() - 10, 3)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(10, 35, 54, 180))
            painter.drawRoundedRect(track, 2, 2)
            fill = QRect(track.x(), track.y(), int(track.width() * min(progress, 100) / 100), track.height())
            painter.setBrush(QColor("#8de45a"))
            painter.drawRoundedRect(fill, 2, 2)
        overlay = str(self.property("overlay") or "")
        if overlay:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#dc3f2d"))
            painter.drawEllipse(self.width() - 18, 2, 15, 15)
            painter.setPen(QColor("white"))
            painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
            painter.drawText(QRect(self.width() - 18, 2, 15, 15),
                             Qt.AlignmentFlag.AlignCenter, overlay[:2])
        painter.end()


class PeekButton(QToolButton):
    """Franja Mostrar escritorio con Aero Peek al entrar y salir."""

    def __init__(self, desktop: QWidget) -> None:
        super().__init__()
        self.desktop = desktop
        self.setObjectName("showDesktopButton")
        self.setFixedSize(11, 42)
        self.setToolTip("Mostrar escritorio — asómate, la TIA no mira")

    def enterEvent(self, event: object) -> None:
        self.desktop.peek_windows(True)
        super().enterEvent(event)

    def leaveEvent(self, event: object) -> None:
        self.desktop.peek_windows(False)
        super().leaveEvent(event)


class Taskbar(QFrame):
    """Barra inferior translúcida, con lanzadores y reloj de la TIA."""

    def __init__(self, desktop: QWidget) -> None:
        super().__init__(desktop)
        self.desktop = desktop
        self.setObjectName("taskbar")
        self.setFixedHeight(48)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(7, 3, 10, 3)
        layout.setSpacing(3)

        self.start_button = QToolButton()
        self.start_button.setObjectName("startOrb")
        self.start_button.setFixedSize(42, 42)
        self.start_button.setIcon(self._start_icon())
        self.start_button.setIconSize(QSize(28, 28))
        self.start_button.setToolTip("Inicio: aquí empieza el papeleo")
        self.start_button.clicked.connect(desktop.toggle_start_menu)
        layout.addWidget(self.start_button)

        self.app_row = QHBoxLayout()
        self.app_row.setSpacing(2)
        layout.addLayout(self.app_row)
        layout.addStretch()

        self.wifi = QToolButton(text="◖")
        self.wifi.setObjectName("trayButton")
        self.wifi.setToolTip("SEÑAL INTERCEPTADA")
        self.battery = QToolButton(text="◧")
        self.battery.setObjectName("trayButton")
        self.battery.setToolTip("Batería: aguanta más que Mortadelo")
        self.clock = QLabel()
        self.clock.setObjectName("taskbarClock")
        self.clock.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.clock.setMinimumWidth(76)
        self.clock.setStyleSheet("color: white; background: transparent; font-weight: bold;")
        self.notifications = QToolButton(text="☏")
        self.notifications.setObjectName("notificationButton")
        self.notifications.setToolTip("Avisos de la TIA (ninguno será urgente, seguro)")
        self.notifications.clicked.connect(desktop.toggle_notifications)
        for widget in (self.wifi, self.battery, self.clock, self.notifications):
            layout.addWidget(widget)
        self.peek_button = PeekButton(desktop)
        layout.addWidget(self.peek_button)

        self._buttons: dict[str, QToolButton] = {}
        self._pinned_app_ids: set[str] = set()
        self._add_pinned_button("explorer", QStyle.StandardPixmap.SP_DirIcon,
                                "Cajón de Dinamita")
        self._add_pinned_button("text_editor", QStyle.StandardPixmap.SP_FileIcon,
                                "Diario de Mortadelo")
        self._add_pinned_button("terminal", QStyle.StandardPixmap.SP_ComputerIcon,
                                "Cajón de Guerra")
        self._add_pinned_button("calculator", QStyle.StandardPixmap.SP_ComputerIcon,
                                "Calculadora")
        self._add_pinned_button("task_manager", QStyle.StandardPixmap.SP_FileDialogDetailedView,
                    "Administrador de tareas")

        timer = QTimer(self)
        timer.timeout.connect(self.update_clock)
        timer.start(1000)
        self.update_clock()

        signal_timer = QTimer(self)
        signal_timer.timeout.connect(self.rotate_signal)
        signal_timer.start(20000)

    def update_clock(self) -> None:
        """Actualiza hora y fecha de la barra."""
        self.clock.setText(datetime.now().strftime("%H:%M\n%d/%m"))

    def rotate_signal(self) -> None:
        """Cambia el símbolo de red: la antena tampoco tiene claro el plan."""
        states = ("◖", "⋮", "≋", "?")
        current = states.index(self.wifi.text()) if self.wifi.text() in states else 0
        self.wifi.setText(states[(current + 1) % len(states)])

    def reposition(self) -> None:
        """Ancla la barra translúcida a lo largo de la parte inferior."""
        self.setGeometry(0, self.desktop.height() - 48,
                         self.desktop.width(), 48)

    def _start_icon(self) -> QIcon:
        """Dibuja un botón P brillante: la TIA no aprobó otro logotipo."""
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        orb = QRadialGradient(10, 8, 24)
        orb.setColorAt(0, QColor("#ffffff"))
        orb.setColorAt(0.35, QColor("#ffe89b"))
        orb.setColorAt(1, QColor("#e89022"))
        painter.setBrush(orb)
        painter.setPen(QColor(255, 255, 255, 230))
        painter.drawEllipse(QRect(2, 2, 28, 28))
        painter.setPen(QColor("#17456c"))
        painter.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "P")
        painter.end()
        return QIcon(pixmap)

    def _add_pinned_button(self, app_id: str, icon: QStyle.StandardPixmap,
                           title: str) -> None:
        """Añade un lanzador fijado al estilo clásico de la barra."""
        button = TaskbarAppButton(self.desktop, app_id)
        button.setParent(self)
        button.setObjectName("taskAppButton")
        button.setIcon(self.style().standardIcon(icon))
        button.setIconSize(QSize(26, 26))
        button.setFixedSize(42, 42)
        button.setToolTip(f"{title} — un clic y ya es asunto de la TIA")
        button.clicked.connect(lambda _, aid=app_id: self.desktop.open_app(aid))
        button.setProperty("appId", app_id)
        self.app_row.addWidget(button)
        self._buttons[app_id] = button
        self._pinned_app_ids.add(app_id)

    def add_app_button(self, app_id: str, title: str) -> None:
        """Marca una aplicación abierta o añade un botón si no estaba fijada."""
        button = self._buttons.get(app_id)
        if button is None:
            button = TaskbarAppButton(self.desktop, app_id)
            button.setParent(self)
            button.setObjectName("taskAppButton")
            button.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileIcon))
            button.setIconSize(QSize(26, 26))
            button.setFixedSize(42, 42)
            button.setToolTip(title)
            button.clicked.connect(lambda _, aid=app_id: self.desktop.window_manager.focus_app(aid))
            button.setProperty("appId", app_id)
            self.app_row.addWidget(button)
            self._buttons[app_id] = button
        self.update_app_button(app_id)

    def update_app_button(self, app_id: str) -> None:
        """Actualiza el contador y el indicador de ventanas activas."""
        button = self._buttons.get(app_id)
        if button is None:
            return
        count = len(self.desktop.window_manager.windows_for_app(app_id))
        if count == 0 and app_id not in self._pinned_app_ids:
            self.app_row.removeWidget(button)
            self._buttons.pop(app_id, None)
            button.hide()
            button.deleteLater()
            return
        button.setProperty("running", count > 0)
        button.setText(str(count) if count > 1 else "")
        button.setFixedWidth(58 if count > 1 else 42)
        button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon if count > 1
            else Qt.ToolButtonStyle.ToolButtonIconOnly
        )
        button.setToolTip(f"{app_id} · {count} ventana(s) abierta(s)")
        button.style().unpolish(button)
        button.style().polish(button)
        button.update()

    def set_progress(self, app_id: str, value: int) -> None:
        """Muestra progreso (0-100) bajo el icono de la aplicación."""
        button = self._buttons.get(app_id)
        if button is not None:
            button.setProperty("progress", min(100, max(0, value)))
            button.update()

    def set_overlay(self, app_id: str, badge: str) -> None:
        """Muestra una insignia corta en la esquina del icono."""
        button = self._buttons.get(app_id)
        if button is not None:
            button.setProperty("overlay", badge[:2])
            button.update()

    def refresh_groups(self) -> None:
        """Recalcula los contadores después del cierre de cualquier ventana."""
        for app_id in tuple(self._buttons):
            self.update_app_button(app_id)

    def contextMenuEvent(self, event: QContextMenuEvent) -> None:
        """Muestra propiedades sencillas de la barra de tareas."""
        menu = QMenu(self)
        menu.addAction("Mostrar escritorio", self.desktop.toggle_show_desktop)
        menu.addAction("Propiedades de la barra", lambda: self.desktop.open_app("settings"))
        menu.exec(event.globalPos())
