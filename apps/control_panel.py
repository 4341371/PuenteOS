"""Panel de control y consolas administrativas simuladas."""

from __future__ import annotations

import os
import platform

from PySide6.QtCore import QSettings
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import (
    QApplication, QLabel, QListWidget, QMessageBox, QPushButton,
    QStackedWidget, QTableWidget, QTableWidgetItem, QTreeWidget,
    QTreeWidgetItem, QVBoxLayout, QHBoxLayout, QWidget,
)

from apps.base_app import AppWindow


CATEGORIES = (
    "Sistema y seguridad", "Red e Internet", "Hardware y sonido",
    "Programas", "Cuentas de usuario", "Apariencia y personalización",
    "Facilidad de acceso",
)


class ControlPanelApp(AppWindow):
    """Centro de control con categorías funcionales y estados simulados."""

    def __init__(self) -> None:
        super().__init__("Panel de control · Centro de papeleo", 860, 570)
        self.category_list = QListWidget()
        self.category_list.addItems(CATEGORIES)
        self.pages = QStackedWidget()
        for category in CATEGORIES:
            self.pages.addWidget(self._category_page(category))
        self.category_list.currentRowChanged.connect(self.pages.setCurrentIndex)
        self.category_list.setCurrentRow(0)
        body = QWidget()
        layout = QHBoxLayout(body)
        layout.addWidget(self.category_list, 1)
        layout.addWidget(self.pages, 3)
        self.set_app_widget(body)

    def _category_page(self, category: str) -> QWidget:
        """Construye controles propios de cada categoría sin tocar ajustes del SO."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel(category))
        descriptions = {
            "Sistema y seguridad": ("Administrador de tareas", "Windows Update", "Firewall", "Copia de seguridad", "Restaurar sistema", "Administración de discos", "Servicios", "Defender", "UAC", "Solucionador de problemas"),
            "Red e Internet": ("Estado de red", "Modo avión", "Mapa de red", "Grupo Hogar", "Escritorio remoto", "Red oculta"),
            "Hardware y sonido": ("Administrador de dispositivos", "Sonido", "Impresoras y escáneres"),
            "Programas": ("Aplicaciones instaladas", "Programas predeterminados", "Mapa de caracteres", "Captura de pantalla", "Desinstalar (prohibido por la TIA)"),
            "Cuentas de usuario": ("Mortadelo Sins", "Invitado de la TIA", "Control parental (simulado)"),
            "Apariencia y personalización": ("Temas", "Fondo de escritorio", "Pantalla", "Fuentes"),
            "Facilidad de acceso": ("Contraste alto", "Texto grande", "Teclado en pantalla", "Lupa"),
        }
        for text in descriptions.get(category, ()):
            button = QPushButton(text)
            button.clicked.connect(lambda _, label=text: self._run_action(label))
            layout.addWidget(button)
        if category == "Sistema y seguridad":
            button = QPushButton("Propiedades del sistema")
            button.clicked.connect(lambda: self._open_tool("system_properties"))
            layout.addWidget(button)
            button = QPushButton("Visor de eventos")
            button.clicked.connect(lambda: self._open_tool("event_viewer"))
            layout.addWidget(button)
        if category == "Hardware y sonido":
            button = QPushButton("Ver dispositivos")
            button.clicked.connect(lambda: self._open_tool("device_manager"))
            layout.addWidget(button)
        if category == "Facilidad de acceso":
            button = QPushButton("Activar / restaurar alto contraste")
            button.clicked.connect(self.toggle_high_contrast)
            layout.addWidget(button)
        layout.addStretch()
        return page

    def _run_action(self, label: str) -> None:
        """Simula operaciones administrativas sin modificar el sistema real."""
        if label == "Administrador de tareas":
            self._open_tool("task_manager")
            return
        tool_ids = {
            "Teclado en pantalla": "onscreen_keyboard",
            "Lupa": "magnifier",
            "Mapa de caracteres": "character_map",
            "Captura de pantalla": "snipping_tool",
        }
        if label in tool_ids:
            self._open_tool(tool_ids[label])
            return
        messages = {
            "Windows Update": "No hay actualizaciones disponibles. Frodo ya revisó (dice).",
            "Firewall": "Protección simulada activa. No se han cambiado reglas reales.",
            "Modo avión": "Modo avión simulado: el escritorio no tiene alas.",
            "Desinstalar (prohibido por la TIA)": "No se puede. La TIA lo prohíbe.",
            "Copia de seguridad": "Punto de respaldo ficticio creado en la imaginación de Mortadelo.",
            "Restaurar sistema": "Punto de restauración simulado. La máquina del tiempo sigue en mantenimiento.",
            "Administración de discos": "Particiones ficticias inspeccionadas; no se ha tocado ningún disco.",
            "Servicios": "Los servicios de puenteOS se administran en modo simulación.",
            "Defender": "Escaneo simulado completo: 0 amenazas y 1 Frodo sin confirmar.",
            "UAC": "Control de cuentas simulado: la TIA pregunta antes de cada ocurrencia.",
            "Escritorio remoto": "Conexiones remotas deshabilitadas en esta simulación.",
            "Red oculta": "No se encontraron redes ocultas. Frodo no cuenta como router.",
            "Solucionador de problemas": "Diagnóstico: Frodo está en todas partes y en ninguna.",
        }
        QMessageBox.information(self, label, messages.get(label, f"{label}: configuración simulada, ningún cambio en el sistema real."))

    def _open_tool(self, app_id: str) -> None:
        """Abre otra consola de puenteOS."""
        from core.window_manager import WindowManager
        WindowManager().open_app(app_id)

    def toggle_high_contrast(self) -> None:
        """Alterna una paleta accesible limitada a la aplicación."""
        app = QApplication.instance()
        if app is None:
            return
        enabled = QSettings("puenteOS", "MortadeloSins").value("high_contrast", False, type=bool)
        palette = QPalette()
        if not enabled:
            palette.setColor(QPalette.ColorRole.Window, __import__("PySide6.QtGui", fromlist=["QColor"]).QColor("#000000"))
            palette.setColor(QPalette.ColorRole.WindowText, __import__("PySide6.QtGui", fromlist=["QColor"]).QColor("#FFFF00"))
            palette.setColor(QPalette.ColorRole.Base, __import__("PySide6.QtGui", fromlist=["QColor"]).QColor("#000000"))
            palette.setColor(QPalette.ColorRole.Text, __import__("PySide6.QtGui", fromlist=["QColor"]).QColor("#FFFF00"))
            app.setPalette(palette)
        else:
            app.setPalette(QApplication.style().standardPalette())
        QSettings("puenteOS", "MortadeloSins").setValue("high_contrast", not enabled)


class DeviceManagerApp(AppWindow):
    """Árbol didáctico de dispositivos que no cambia controladores reales."""

    def __init__(self) -> None:
        super().__init__("Administrador de dispositivos (simulado)", 650, 540)
        tree = QTreeWidget()
        tree.setHeaderLabel("Hardware del equipo · simulación")
        devices = {
            "Adaptadores de pantalla": ("Aero Calva Display 141",),
            "Adaptadores de red": ("Wi-Fi de la TIA (interceptado)", "Ethernet"),
            "Audio": ("Altavoces: ¡PUM!", "Micrófono confidencial"),
            "Discos": ("Disco C: (virtual)", "Papelera de puenteOS"),
            "Teclados": ("Teclado estándar", "Tecla Frodo (no encontrada)"),
        }
        for category, names in devices.items():
            parent = QTreeWidgetItem([category])
            tree.addTopLevelItem(parent)
            for name in names:
                parent.addChild(QTreeWidgetItem([name]))
            parent.setExpanded(True)
        self.set_app_widget(tree)


class EventViewerApp(AppWindow):
    """Visor de eventos ficticios, solo lectura."""

    def __init__(self) -> None:
        super().__init__("Visor de eventos de la TIA", 760, 500)
        table = QTableWidget(5, 3)
        table.setHorizontalHeaderLabels(["Hora", "Tipo", "Evento"])
        rows = [
            ("Ahora", "Información", "puenteOS inició sin explotar"),
            ("Hace 2 min", "Advertencia", "Frodo visto en ninguna parte"),
            ("Hace 5 min", "Información", "Brillo de calva dentro de parámetros"),
            ("Hace 8 min", "Error", "El informe de la TIA se perdió (otra vez)"),
            ("Hace 10 min", "Información", "No se ejecutaron comandos de apagado real"),
        ]
        for row, values in enumerate(rows):
            for column, value in enumerate(values):
                table.setItem(row, column, QTableWidgetItem(value))
        self.set_app_widget(table)


class SystemPropertiesApp(AppWindow):
    """Resumen del equipo y de la simulación."""

    def __init__(self) -> None:
        super().__init__("Propiedades del sistema", 560, 400)
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("puenteOS · Edición Caída en la Sopa"))
        layout.addWidget(QLabel(f"Sistema anfitrión: {platform.system()} {platform.release()}"))
        layout.addWidget(QLabel(f"Arquitectura: {platform.machine()} · CPU: {os.cpu_count() or 'desconocida'} núcleos"))
        layout.addWidget(QLabel(f"Proceso puenteOS: PID {os.getpid()}"))
        layout.addWidget(QLabel("Estado del PC: encendido. No se permiten apagados desde esta ventana."))
        layout.addStretch()
        self.set_app_widget(page)
