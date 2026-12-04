"""Menú de inicio flotante de puenteOS."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QMessageBox, QPushButton, QVBoxLayout, QWidget,
)


class StartMenu(QFrame):
    """Panel principal con búsqueda, apps y acción de apagado simulada."""

    def __init__(self, desktop: object) -> None:
        super().__init__(desktop)
        self.desktop = desktop
        self.setObjectName("startMenu")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Popup)
        self.setFixedSize(440, 500)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 9)
        layout.setSpacing(8)

        header = QWidget()
        header.setObjectName("startMenuHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 5, 10, 5)
        portrait = QLabel("◉")
        portrait.setObjectName("startAvatar")
        portrait.setFixedSize(48, 48)
        portrait.setAlignment(Qt.AlignmentFlag.AlignCenter)
        identity = QVBoxLayout()
        name = QLabel("Mortadelo Sins")
        name.setObjectName("startUserName")
        subtitle = QLabel("Agente 141 · pelo: ninguno")
        subtitle.setObjectName("startUserSubtitle")
        identity.addWidget(name)
        identity.addWidget(subtitle)
        header_layout.addWidget(portrait)
        header_layout.addLayout(identity)
        header_layout.addStretch()
        layout.addWidget(header)

        body = QHBoxLayout()
        body.setSpacing(8)
        self.app_list = QListWidget()
        self.app_list.setObjectName("startAppList")
        self.app_list.setMinimumWidth(245)
        self.apps = (
            ("📁  Cajón de Dinamita", "explorer"),
            (">_  Cajón de Guerra", "terminal"),
            ("📒  Diario de Mortadelo", "text_editor"),
            ("◉  Mi Calva", "calva"),
            ("👀  Frodo.exe", "frodo"),
            ("🎨  Cajón de Pintura", "paint"),
            ("1+1  Calculadora", "calculator"),
            ("🗺  Mapa de la TIA", "image_viewer"),
            ("⚙  Ajustes de la TIA", "settings"),
            ("▶  Reproductor", "media_player"),
            ("▣  Equipo", "explorer"),
            ("⚙  Panel de control", "control_panel"),
            ("▤  Administrador de tareas", "task_manager"),
            ("▧  Administrador de dispositivos", "device_manager"),
            ("▦  Visor de eventos", "event_viewer"),
            ("▣  Recortes", "snipping_tool"),
            ("⌕  Lupa", "magnifier"),
            ("⌨  Teclado en pantalla", "onscreen_keyboard"),
            ("Ω  Mapa de caracteres", "character_map"),
        )
        for label, app_id in self.apps:
            self.app_list.addItem(label)
            self.app_list.item(self.app_list.count() - 1).setData(
                Qt.ItemDataRole.UserRole, app_id
            )
        self.app_list.itemDoubleClicked.connect(
            lambda item: self.launch(item.data(Qt.ItemDataRole.UserRole))
        )
        body.addWidget(self.app_list, 3)

        links = QWidget()
        links.setObjectName("startLinks")
        link_layout = QVBoxLayout(links)
        link_layout.setContentsMargins(4, 8, 4, 8)
        link_layout.addWidget(QLabel("DESTACADOS"))
        for label, app_id in (
            ("Documentos", "explorer"), ("Imágenes", "image_viewer"),
            ("Música", "media_player"), ("Equipo", "explorer"),
            ("Panel de control", "settings"), ("Ayuda y soporte", "frodo"),
        ):
            link = QPushButton(label)
            link.setObjectName("startLinkButton")
            link.clicked.connect(lambda _, aid=app_id: self.launch(aid))
            link_layout.addWidget(link)
        link_layout.addStretch()
        body.addWidget(links, 2)
        layout.addLayout(body, 1)

        footer = QHBoxLayout()
        footer.setSpacing(7)
        self.search = QLineEdit()
        self.search.setObjectName("startSearch")
        self.search.setPlaceholderText("Buscar programas y archivos")
        self.search.textChanged.connect(self.filter_apps)
        shutdown = QPushButton("Apagar")
        shutdown.setObjectName("shutdownButton")
        shutdown.setToolTip("Solo apagamos esta simulación. El PC sigue ahí.")
        shutdown.clicked.connect(self.shutdown_simulation)
        footer.addWidget(self.search, 1)
        footer.addWidget(shutdown)
        layout.addLayout(footer)
        self.hide()

    def reposition(self) -> None:
        """Coloca el menú justo encima del botón Inicio."""
        self.setFixedHeight(min(500, max(360, self.desktop.height() - 56)))
        self.move(6, max(4, self.desktop.height() - self.height() - 48))

    def filter_apps(self, query: str) -> None:
        """Filtra los programas; Frodo no se deja encontrar ni aquí."""
        normalized = query.casefold().strip()
        for index in range(self.app_list.count()):
            item = self.app_list.item(index)
            item.setHidden(normalized not in item.text().casefold())

    def launch(self, app_id: str) -> None:
        """Lanza una app y oculta el menú."""
        self.hide()
        self.desktop.open_app(app_id)

    def shutdown_simulation(self) -> None:
        """Solicita confirmación y muestra el apagado únicamente dentro de la app."""
        answer = QMessageBox.question(
            self, "Apagar simulación", "¿Cerrar puenteOS? El PC no sufrirá daños.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.hide()
        from ui.shutdown_screen import ShutdownScreen
        self.shutdown = ShutdownScreen()
        self.shutdown.showFullScreen()
