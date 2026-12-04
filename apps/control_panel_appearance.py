"""Apariencia, perfiles y accesibilidad del Panel de control."""

from __future__ import annotations

from PySide6.QtCore import QSettings, Qt
from PySide6.QtGui import QColor, QGuiApplication
from PySide6.QtWidgets import (
    QComboBox, QColorDialog, QFontDialog, QLabel, QPushButton, QSlider,
)


class ControlActionAppearance:
    """Acciones visuales limitadas a widgets de puenteOS."""

    def _show_defaults(self) -> None:
        """Ofrece abrir enlaces con la aplicación predeterminada del host."""
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices
        button = QPushButton("Probar navegador predeterminado")
        button.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://example.com")))
        self.body.addWidget(QLabel("puenteOS no reemplaza asociaciones del equipo. Esta prueba solo abre una página al pulsarla."))
        self.body.addWidget(button)

    def _build_user_profile(self) -> None:
        """Guarda el perfil activo dentro de la sesión simulada."""
        profiles = QComboBox()
        profiles.addItems(["Mortadelo Sins", "Invitado de la TIA"])
        profiles.setCurrentText(self.settings.value("active_profile", "Mortadelo Sins"))
        save = QPushButton("Usar este perfil")
        save.clicked.connect(lambda: self._save_profile(profiles.currentText()))
        self.body.addWidget(profiles)
        self.body.addWidget(save)

    def _save_profile(self, name: str) -> None:
        self.settings.setValue("active_profile", name)
        self.status.setText(f"Perfil activo de puenteOS: {name}. No se creó cuenta en el sistema anfitrión.")

    def _build_theme(self) -> None:
        """Aplica tema y acento local a la instancia de QApplication."""
        theme = QComboBox()
        theme.addItems(["Aero azul", "Contraste alto", "TIA claro"])
        theme.setCurrentText(self.settings.value("appearance/theme", "Aero azul"))
        theme.currentTextChanged.connect(self._apply_theme)
        self._apply_theme(theme.currentText())
        accent = QPushButton("Elegir color de acento")
        accent.clicked.connect(self._choose_accent)
        self.body.addWidget(theme)
        self.body.addWidget(accent)
        if self.action == "Fondo de escritorio":
            self.body.addWidget(QLabel("Fondos instalados: Calva solar azul. El fondo se dibuja con QPainter, no se descarga."))

    def _apply_theme(self, theme: str) -> None:
        """Aplica uno de los temas propios de la aplicación."""
        self.settings.setValue("appearance/theme", theme)
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            return
        if not hasattr(app, "_puente_base_stylesheet"):
            app._puente_base_stylesheet = app.styleSheet()
        if theme == "Contraste alto":
            app.setStyleSheet(app._puente_base_stylesheet + "\n"
                "QWidget { color: #ffff00 !important; background-color: #000000; }"
                "QPushButton, QToolButton, QLineEdit, QPlainTextEdit, QTextEdit, QListWidget {"
                "color: #ffff00; background: #000000; border: 2px solid #ffff00; }")
            self.status.setText("Contraste alto activado en puenteOS. El escritorio anfitrión no cambia.")
        elif theme == "TIA claro":
            app.setStyleSheet(app._puente_base_stylesheet + "\n"
                "#appShell { background: #fff8df; border-color: #b28a30; }"
                "#titleBar { background: #d7b85c; } #windowTitle { color: #30250b; }")
            self.status.setText("Tema TIA aplicado. El papeleo ahora resalta en amarillo.")
        else:
            app.setStyleSheet(app._puente_base_stylesheet)
            self.status.setText("Tema Aero azul restaurado.")

    def _choose_accent(self) -> None:
        """Guarda color de acento y aplica borde enfocado a los widgets."""
        current = QColor(self.settings.value("appearance/accent", "#4d9dd0"))
        color = QColorDialog.getColor(current, self)
        if not color.isValid():
            return
        self.settings.setValue("appearance/accent", color.name())
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is not None:
            base = getattr(app, "_puente_base_stylesheet", app.styleSheet())
            base = base.split("/* accent override */")[0]
            app._puente_base_stylesheet = base + f"\n/* accent override */\nQPushButton:focus, QToolButton:focus {{ border: 2px solid {color.name()}; }}"
            app.setStyleSheet(app._puente_base_stylesheet)
        self.status.setText(f"Acento guardado: {color.name()}")

    def _show_displays(self) -> None:
        """Enumera monitores y resolución actual en solo lectura."""
        for index, screen in enumerate(QGuiApplication.screens(), start=1):
            geometry = screen.geometry()
            self.body.addWidget(QLabel(
                f"Pantalla {index}: {screen.name()} · {geometry.width()}×{geometry.height()} · escala {screen.devicePixelRatio():.2f}"
            ))
        self.body.addWidget(QLabel("La resolución anfitriona no se cambia desde puenteOS."))

    def _choose_font(self) -> None:
        """Cambia la familia tipográfica solo en la aplicación."""
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            return
        font, accepted = QFontDialog.getFont(app.font(), self)
        if not accepted:
            return
        app.setFont(font)
        self.settings.setValue("appearance/font_family", font.family())
        base = getattr(app, "_puente_base_stylesheet", app.styleSheet())
        app._puente_base_stylesheet = base + f'\n* {{ font-family: "{font.family()}"; }}'
        app.setStyleSheet(app._puente_base_stylesheet)
        self.status.setText(f"Fuente de puenteOS: {font.family()}")

    def _build_large_text(self) -> None:
        """Aplica escala tipográfica a los widgets del escritorio simulado."""
        scale = QSlider(Qt.Orientation.Horizontal)
        scale.setRange(9, 18)
        scale.setValue(int(self.settings.value("accessibility/font_size", 9)))
        scale.valueChanged.connect(self._apply_font_size)
        self.body.addWidget(QLabel("Tamaño de letra (puntos)"))
        self.body.addWidget(scale)
        self.status.setText("El tamaño solo cambia los widgets de puenteOS.")

    def _apply_font_size(self, point_size: int) -> None:
        """Aplica el tamaño elegido a toda la aplicación."""
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            return
        self.settings.setValue("accessibility/font_size", point_size)
        base = getattr(app, "_puente_base_stylesheet", app.styleSheet())
        app._puente_base_stylesheet = base + f"\n* {{ font-size: {point_size}pt; }}"
        app.setStyleSheet(app._puente_base_stylesheet)
        self.status.setText(f"Tamaño aplicado: {point_size} pt")
