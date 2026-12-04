"""Ajustes centrales de puenteOS."""

from __future__ import annotations

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import (
    QColorDialog, QCheckBox, QComboBox, QLabel, QListWidget,
    QMessageBox, QPushButton, QSlider, QSplitter, QStackedWidget,
    QTableWidget, QVBoxLayout, QWidget,
)

from apps.base_app import AppWindow


class SettingsApp(AppWindow):
    """Administra personalización y opciones de las simulación."""

    def __init__(self) -> None:
        super().__init__("Ajustes de la TIA", 880, 580)
        splitter = QSplitter()
        sidebar = QListWidget()
        sidebar.addItems(["Personalización", "Red", "Aplicaciones", "Terminal", "Atajos", "Sobre puenteOS"])
        pages = QStackedWidget()
        pages.addWidget(self.personalization())
        pages.addWidget(self.network())
        pages.addWidget(self.applications())
        pages.addWidget(self.terminal())
        pages.addWidget(self.shortcuts())
        pages.addWidget(self.about())
        sidebar.currentRowChanged.connect(pages.setCurrentIndex)
        splitter.addWidget(sidebar)
        splitter.addWidget(pages)
        self.set_app_widget(splitter)

    def personalization(self) -> QWidget:
        """Crea opciones visuales y de sonido."""
        page = QWidget()
        layout = QVBoxLayout(page)
        theme = QComboBox()
        theme.addItems(["Claro", "Oscuro", "TIA"])
        sound = QCheckBox("Sonidos activados")
        sound.setChecked(True)
        volume = QSlider()
        volume.setRange(0, 100)
        volume.setValue(70)
        color = QPushButton("Elegir acento")
        color.clicked.connect(lambda: QColorDialog.getColor())
        layout.addWidget(theme)
        layout.addWidget(sound)
        layout.addWidget(volume)
        layout.addWidget(color)
        layout.addStretch()
        return page

    def network(self) -> QWidget:
        """Lista redes ficticias disponibles."""
        page = QWidget()
        layout = QVBoxLayout(page)
        networks = QListWidget()
        networks.addItems(["TIA_Guest", "Frodo_No_Tocar", "Red_Segura_de_Mortadelo", "CAFETERIA_TIA"])
        layout.addWidget(networks)
        layout.addWidget(QLabel("Conectado a TIA_Guest"))
        return page

    def applications(self) -> QWidget:
        """Lista aplicaciones con desinstalación bloqueada."""
        page = QWidget()
        layout = QVBoxLayout(page)
        table = QTableWidget(11, 3)
        table.setHorizontalHeaderLabels(["Nombre", "Versión", "Tamaño"])
        names = ["Cajón de Dinamita", "Cajón de Guerra", "Diario", "Mi Calva", "Frodo.exe"]
        for row, name in enumerate(names):
            table.setItem(row, 0, __import__("PySide6.QtWidgets", fromlist=["QTableWidgetItem"]).QTableWidgetItem(name))
        layout.addWidget(table)
        remove = QPushButton("Desinstalar")
        remove.clicked.connect(lambda: QMessageBox.information(self, "TIA", "No se puede. La TIA lo prohíbe."))
        layout.addWidget(remove)
        return page

    def terminal(self) -> QWidget:
        """Opciones de shell y tipografía."""
        page = QWidget()
        layout = QVBoxLayout(page)
        shell = QComboBox()
        shell.addItems(["bash", "cmd", "powershell"])
        layout.addWidget(QLabel("Shell"))
        layout.addWidget(shell)
        layout.addStretch()
        return page

    def shortcuts(self) -> QWidget:
        """Muestra atajos principales."""
        table = QTableWidget(6, 2)
        table.setHorizontalHeaderLabels(["Acción", "Atajo"])
        rows = [("Inicio", "Ctrl+Escape"), ("BSOD", "Ctrl+Alt+Delete"), ("Explorador", "Ctrl+Shift+E"), ("Terminal", "Ctrl+Shift+T"), ("Alt+Tab", "Alt+Tab"), ("Apagar", "Ctrl+Shift+P")]
        for row, (action, shortcut) in enumerate(rows):
            table.setItem(row, 0, __import__("PySide6.QtWidgets", fromlist=["QTableWidgetItem"]).QTableWidgetItem(action))
            table.setItem(row, 1, __import__("PySide6.QtWidgets", fromlist=["QTableWidgetItem"]).QTableWidgetItem(shortcut))
        return table

    def about(self) -> QWidget:
        """Muestra identidad y licencia de puenteOS."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("puenteOS — Mi Calva y yo"))
        layout.addWidget(QLabel("Versión 1.0 (Edición Caída en la Sopa)"))
        layout.addWidget(QLabel("Diseñado por Mortadelo Sins"))
        layout.addWidget(QLabel("Universal: Windows, Linux, macOS"))
        layout.addWidget(QLabel("© 1958-2026 TIA. Todos los derechos reservados."))
        layout.addStretch()
        return page
