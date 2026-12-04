"""Administrador de tareas informativo y seguro de puenteOS."""

from __future__ import annotations

import os
import getpass
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QFormLayout, QLabel, QMessageBox, QProgressBar, QPushButton,
    QTabWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from apps.base_app import AppWindow


class TaskManagerApp(AppWindow):
    """Muestra procesos y recursos; no permite matar procesos del equipo."""

    def __init__(self) -> None:
        super().__init__("Administrador de tareas · ¡que nadie toque el botón rojo!", 900, 600)
        self.tabs = QTabWidget()
        self.process_table = QTableWidget(0, 4)
        self.process_table.setHorizontalHeaderLabels(["PID", "Proceso", "Memoria", "Usuario"])
        self.process_table.horizontalHeader().setStretchLastSection(True)
        self.tabs.addTab(self._process_page(), "Procesos")
        self.tabs.addTab(self._service_page(), "Servicios")
        self.tabs.addTab(self._performance_page(), "Rendimiento")
        self.tabs.addTab(self._startup_page(), "Inicio")
        self.tabs.addTab(self._users_page(), "Usuarios")
        self.tabs.addTab(self._details_page(), "Detalles")
        self.set_app_widget(self.tabs)
        self.refresh_processes()
        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.refresh_processes)
        self.refresh_timer.start(3000)

    def _process_page(self) -> QWidget:
        """Construye una tabla de lectura de /proc en Linux."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Vista informativa; los procesos del equipo están a salvo."))
        layout.addWidget(self.process_table)
        stop = QPushButton("Finalizar proceso (deshabilitado por la TIA)")
        stop.setEnabled(False)
        stop.setToolTip("No ejecutamos kill ni otras ideas peligrosas.")
        layout.addWidget(stop)
        return page

    def _service_page(self) -> QWidget:
        """Muestra servicios ficticios, editables solo dentro de la simulación."""
        page = QWidget()
        layout = QVBoxLayout(page)
        table = QTableWidget(3, 3)
        table.setHorizontalHeaderLabels(["Servicio", "Estado", "Tipo"])
        rows = [
            ("Gestor de ventanas puenteOS", "En ejecución", "Simulado"),
            ("Frodo Security Service", "En pausa (dice que no está)", "Simulado"),
            ("Actualizaciones de la TIA", "Detenido", "Simulado"),
        ]
        for row, values in enumerate(rows):
            for column, value in enumerate(values):
                table.setItem(row, column, QTableWidgetItem(value))
        toggle = QPushButton("Iniciar / detener servicio seleccionado")
        toggle.clicked.connect(lambda: self._toggle_service(table))
        layout.addWidget(table)
        layout.addWidget(toggle)
        return page

    def _toggle_service(self, table: QTableWidget) -> None:
        """Cambia el estado de una fila ficticia, no el servicio del sistema."""
        row = table.currentRow()
        if row < 0:
            return
        cell = table.item(row, 1)
        if cell:
            cell.setText("En ejecución" if cell.text() != "En ejecución" else "Detenido")

    def _performance_page(self) -> QWidget:
        """Presenta carga aproximada y memoria sin dependencias externas."""
        page = QWidget()
        layout = QFormLayout(page)
        self.cpu_bar = QProgressBar()
        self.ram_bar = QProgressBar()
        self.disk_bar = QProgressBar()
        self.cpu_label = QLabel("Carga media del sistema")
        self.ram_label = QLabel("Memoria disponible")
        layout.addRow("CPU (carga aproximada)", self.cpu_bar)
        layout.addRow("RAM", self.ram_bar)
        layout.addRow("Disco de usuario", self.disk_bar)
        layout.addRow("Nota de Mortadelo", self.cpu_label)
        layout.addRow("Memoria", self.ram_label)
        self.refresh_performance()
        timer = QTimer(self)
        timer.timeout.connect(self.refresh_performance)
        timer.start(4000)
        self.performance_timer = timer
        return page

    def refresh_performance(self) -> None:
        """Actualiza valores de carga, RAM y disco disponibles."""
        try:
            load = os.getloadavg()[0] / max(1, os.cpu_count() or 1)
            cpu = min(100, max(0, int(load * 100)))
            self.cpu_label.setText(f"Carga: {cpu}% · el ventilador no ha presentado queja formal")
            self.cpu_bar.setValue(cpu)
        except (AttributeError, OSError):
            self.cpu_label.setText("Carga no disponible en este equipo")
        total_kb = available_kb = 0
        meminfo = Path("/proc/meminfo")
        if meminfo.exists():
            try:
                values = {}
                for line in meminfo.read_text(encoding="ascii").splitlines():
                    key, value = line.split(":", 1)
                    values[key] = int(value.strip().split()[0])
                total_kb = values.get("MemTotal", 0)
                available_kb = values.get("MemAvailable", 0)
            except (OSError, ValueError, IndexError):
                pass
        if total_kb:
            used = 100 - int(available_kb * 100 / total_kb)
            self.ram_bar.setValue(used)
            self.ram_label.setText(f"{available_kb // 1024:,} MB disponibles")
        usage = __import__("shutil").disk_usage(Path.home())
        self.disk_bar.setValue(int(100 * (usage.total - usage.free) / max(1, usage.total)))

    def _startup_page(self) -> QWidget:
        """Lista aplicaciones de puenteOS configuradas para el escritorio."""
        page = QWidget()
        layout = QVBoxLayout(page)
        table = QTableWidget(5, 2)
        table.setHorizontalHeaderLabels(["Aplicación", "Inicio automático"])
        for row, name in enumerate(("puenteOS Shell", "Bandeja de la TIA", "Frodo Watcher", "Calva Monitor", "Actualizador ficticio")):
            table.setItem(row, 0, QTableWidgetItem(name))
            table.setItem(row, 1, QTableWidgetItem("No" if row > 0 else "Sí"))
        layout.addWidget(QLabel("Solo se enumeran componentes de esta simulación."))
        layout.addWidget(table)
        return page

    def _users_page(self) -> QWidget:
        """Muestra usuarios informativos de la aplicación."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel(f"Sesión local: {getpass.getuser()}"))
        layout.addWidget(QLabel("Perfil puenteOS: Mortadelo Sins · Agente 141"))
        layout.addStretch()
        return page

    def _details_page(self) -> QWidget:
        """Expone detalles del proceso de la sesión sin acciones destructivas."""
        page = QWidget()
        layout = QVBoxLayout(page)
        details = QTableWidget(3, 2)
        details.setHorizontalHeaderLabels(["Propiedad", "Valor"])
        values = (("PID puenteOS", str(os.getpid())),
                  ("Intérprete", os.path.basename(os.sys.executable)),
                  ("Estado", "Operativa (de momento)"))
        for row, pair in enumerate(values):
            details.setItem(row, 0, QTableWidgetItem(pair[0]))
            details.setItem(row, 1, QTableWidgetItem(pair[1]))
        layout.addWidget(details)
        return page

    def refresh_processes(self) -> None:
        """Lee nombres y memoria residente desde /proc cuando está disponible."""
        rows: list[tuple[str, str, str, str]] = []
        proc = Path("/proc")
        if proc.is_dir():
            page_size = os.sysconf("SC_PAGE_SIZE")
            for entry in proc.iterdir():
                if not entry.name.isdigit():
                    continue
                try:
                    status = (entry / "status").read_text(encoding="utf-8")
                    values = {line.split(":", 1)[0]: line.split(":", 1)[1].strip()
                              for line in status.splitlines() if ":" in line}
                    name = values.get("Name", "?")
                    memory_kb = int(values.get("VmRSS", "0 kB").split()[0])
                    rows.append((entry.name, name, f"{memory_kb:,} KB", values.get("Uid", "—").split()[0]))
                except (OSError, ValueError, IndexError):
                    continue
        if not rows:
            rows = [(str(os.getpid()), "puenteOS", "—", getpass.getuser())]
        rows.sort(key=lambda row: row[1].casefold())
        self.process_table.setRowCount(min(120, len(rows)))
        for row, values in enumerate(rows[:120]):
            for column, value in enumerate(values):
                self.process_table.setItem(row, column, QTableWidgetItem(value))
