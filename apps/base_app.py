"""Ventana base común para todas las aplicaciones."""

from __future__ import annotations

from collections import deque
from time import monotonic
from typing import Any

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QPoint, QRect, Qt, Signal
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QApplication, QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel,
    QMainWindow, QToolButton, QVBoxLayout, QWidget,
)


class AppWindow(QMainWindow):
    """Ventana frameless con barra de título y acciones básicas."""

    closed = Signal()

    def __init__(self, title: str, width: int = 800, height: int = 560) -> None:
        super().__init__()
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(width, height)
        self._normal_geometry = self.geometry()
        self._is_maximized = False
        self._sim_minimized = False
        self._snap_kind: str | None = None
        self._drag_history: deque[tuple[float, int, int]] = deque()
        self._snap_preview: QFrame | None = None

        shell = QFrame()
        shell.setObjectName("appShell")
        shell.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        central = QWidget(self)
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(6, 6, 6, 6)
        outer.setSpacing(0)
        outer.addWidget(shell)
        layout = QVBoxLayout(shell)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        title_bar = QFrame()
        title_bar.setObjectName("titleBar")
        title_bar.setFixedHeight(34)
        title_layout = QHBoxLayout(title_bar)
        title_layout.setContentsMargins(10, 0, 4, 0)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("windowTitle")
        title_layout.addWidget(self.title_label)
        title_layout.addStretch()

        self.min_button = QToolButton(text="—")
        self.max_button = QToolButton(text="□")
        self.close_button = QToolButton(text="✕")
        self.min_button.setObjectName("windowMinButton")
        self.max_button.setObjectName("windowMaxButton")
        self.close_button.setObjectName("windowCloseButton")
        for button in (self.min_button, self.max_button, self.close_button):
            button.setFixedSize(30, 30)
            title_layout.addWidget(button)
        self.min_button.clicked.connect(self.minimize_simulated)
        self.max_button.clicked.connect(self.toggle_maximize)
        self.close_button.clicked.connect(self.close)

        layout.addWidget(title_bar)
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(8, 8, 8, 8)
        layout.addWidget(self.content)

        self.title_bar = title_bar
        title_bar.setMouseTracking(True)
        title_bar.mousePressEvent = self._title_press
        title_bar.mouseMoveEvent = self._title_move
        title_bar.mouseReleaseEvent = self._title_release
        title_bar.mouseDoubleClickEvent = lambda _: self.toggle_maximize()
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setOffset(0, 8)
        shell.setGraphicsEffect(shadow)

    def set_app_widget(self, widget: QWidget) -> None:
        """Coloca el contenido principal dentro de la ventana."""
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.content_layout.addWidget(widget)

    def toggle_maximize(self) -> None:
        """Alterna entre maximizada y geometría normal."""
        if self._is_maximized or self._snap_kind is not None:
            self.setGeometry(self._normal_geometry)
            self._is_maximized = False
            self._snap_kind = None
        else:
            self._normal_geometry = self.geometry()
            desktop = self.parentWidget()
            if desktop is not None and desktop.objectName() == "desktop":
                area = desktop.rect().adjusted(0, 0, 0, -48)
            else:
                screen = self.screen()
                if screen is None:
                    return
                area = screen.availableGeometry().adjusted(0, 0, 0, -48)
            self.setGeometry(area)
            self._is_maximized = True

    def minimize_simulated(self) -> None:
        """Oculta esta subventana sin minimizar puenteOS en el host."""
        self._sim_minimized = True
        self.hide()

    def restore_simulated(self) -> None:
        """Restaura una subventana oculta dentro del escritorio virtual."""
        if self._sim_minimized:
            self._sim_minimized = False
            self.show()
        elif not self.isVisible():
            self.show()

    def _title_press(self, event: Any) -> None:
        self._drag_pos = event.globalPosition().toPoint()
        self._dragging = False
        self._drag_original_geometry = (
            self._normal_geometry if self._is_maximized or self._snap_kind is not None
            else self.geometry()
        )
        self._drag_history.clear()

    def _title_move(self, event: Any) -> None:
        if not hasattr(self, "_drag_pos") or not (event.buttons() & Qt.MouseButton.LeftButton):
            return
        current = event.globalPosition().toPoint()
        delta = current - self._drag_pos
        if not self._dragging and delta.manhattanLength() < 5:
            return
        if not self._dragging:
            self._dragging = True
            if self._is_maximized or self._snap_kind is not None:
                self.setGeometry(self._normal_geometry)
                self._is_maximized = False
                self._snap_kind = None
        self.move(self.pos() + delta)
        self._drag_pos = current
        self._track_shake(delta)
        self._update_snap_preview(current)

    def _title_release(self, event: Any) -> None:
        """Aplica el ajuste al borde al soltar la barra de título."""
        if self._snap_preview is not None:
            self._snap_preview.hide()
        if self._dragging and self._snap_kind is not None and self._snap_rect is not None:
            self._normal_geometry = self._drag_original_geometry
            self.setGeometry(self._snap_rect)
            self._is_maximized = self._snap_kind == "maximize"
        self._dragging = False

    def _snap_geometry(self, point: QPoint) -> tuple[str, QRect] | None:
        """Devuelve la geometría Aero correspondiente al borde alcanzado."""
        desktop = self.parentWidget()
        if desktop is None:
            screen = self.screen()
            if screen is None:
                return None
            area = screen.availableGeometry().adjusted(0, 0, 0, -48)
            local_point = point
        else:
            area = desktop.rect().adjusted(0, 0, 0, -48)
            local_point = desktop.mapFromGlobal(point)
        x, y = local_point.x(), local_point.y()
        left, top = area.left(), area.top()
        right, bottom = area.right(), area.bottom()
        mid_x, mid_y = area.center().x(), area.center().y()
        if x <= left + 14 and y <= top + 18:
            return "top-left", QRect(left, top, area.width() // 2, area.height() // 2)
        if x >= right - 14 and y <= top + 18:
            return "top-right", QRect(mid_x + 1, top, area.width() // 2, area.height() // 2)
        if x <= left + 14 and y >= bottom - 18:
            return "bottom-left", QRect(left, mid_y + 1, area.width() // 2, area.height() // 2)
        if x >= right - 14 and y >= bottom - 18:
            return "bottom-right", QRect(mid_x + 1, mid_y + 1,
                                          area.width() // 2, area.height() // 2)
        if y <= top + 8:
            return "maximize", area
        if x <= left + 8:
            return "left", QRect(left, top, area.width() // 2, area.height())
        if x >= right - 8:
            return "right", QRect(mid_x + 1, top, area.width() // 2, area.height())
        return None

    def _update_snap_preview(self, point: QPoint) -> None:
        """Muestra una zona azul translúcida antes de soltar la ventana."""
        snap = self._snap_geometry(point)
        self._snap_kind = snap[0] if snap else None
        self._snap_rect = snap[1] if snap else None
        desktop = self.parentWidget()
        if desktop is None or desktop.objectName() != "desktop":
            desktop = next((widget for widget in QApplication.topLevelWidgets()
                            if widget.objectName() == "desktop"), None)
        if snap is None or desktop is None:
            if self._snap_preview is not None:
                self._snap_preview.hide()
            return
        if self._snap_preview is None or self._snap_preview.parentWidget() is not desktop:
            self._snap_preview = QFrame(desktop)
            self._snap_preview.setObjectName("snapPreview")
            self._snap_preview.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._snap_preview.setGeometry(snap[1])
        self._snap_preview.show()
        self._snap_preview.raise_()

    def _track_shake(self, delta: QPoint) -> None:
        """Detecta sacudidas rápidas del título para minimizar otras ventanas."""
        dx, dy = delta.x(), delta.y()
        if max(abs(dx), abs(dy)) < 14:
            return
        direction = (1 if dx > 0 else -1, 0) if abs(dx) >= abs(dy) else (0, 1 if dy > 0 else -1)
        now = monotonic()
        self._drag_history.append((now, direction[0], direction[1]))
        while self._drag_history and now - self._drag_history[0][0] > 0.85:
            self._drag_history.popleft()
        directions = [(x, y) for _, x, y in self._drag_history]
        reversals = sum(
            first[0] == -second[0] and first[1] == -second[1]
            for first, second in zip(directions, directions[1:])
        )
        if reversals >= 4 and len(directions) >= 5:
            from core.window_manager import WindowManager
            WindowManager().minimize_others(self)
            self._drag_history.clear()

    def closeEvent(self, event: QCloseEvent) -> None:
        """Aplica una animación breve antes de cerrar."""
        if getattr(self, "_closing", False):
            event.accept()
            self.closed.emit()
            return
        event.ignore()
        self._closing = True
        animation = QPropertyAnimation(self, b"windowOpacity")
        animation.setDuration(180)
        animation.setStartValue(1.0)
        animation.setEndValue(0.0)
        animation.setEasingCurve(QEasingCurve.OutCubic)
        animation.finished.connect(lambda: super(AppWindow, self).close())
        animation.start()
        self._close_animation = animation
