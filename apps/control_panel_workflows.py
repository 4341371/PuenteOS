"""Flujos de mantenimiento local del Panel de control."""

from __future__ import annotations

import json
import ast
import platform
import shutil
import socket
from pathlib import Path
from typing import Any

from PySide6.QtCore import QSettings, QStandardPaths, QStorageInfo, Qt
from PySide6.QtWidgets import (
    QLabel, QListWidget, QMessageBox, QPushButton, QCheckBox, QSlider,
    QLineEdit,
)


class ControlActionWorkflows:
    """Comprobaciones y estados simulados sin cambiar el SO anfitrión."""

    def _run_check(self) -> None:
        """Ejecuta comprobaciones locales, sin descargar ni instalar software."""
        if self.action == "Windows Update":
            self.status.setText("Comprobación completada: puenteOS está al día. No se consultó ni modificó el sistema anfitrión.")
        elif self.action == "Defender":
            root = Path(__file__).resolve().parent.parent
            checked = 0
            failures: list[str] = []
            for package in (root / "apps", root / "core", root / "ui"):
                for source in package.glob("*.py"):
                    try:
                        if source.stat().st_size > 1_000_000:
                            continue
                        ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
                        checked += 1
                    except (OSError, UnicodeDecodeError, SyntaxError) as error:
                        failures.append(f"{source.name}: {error}")
            outcome = "sin errores" if not failures else f"{len(failures)} error(es): " + "; ".join(failures[:5])
            self.status.setText(f"Revisión sintáctica local: {checked} módulos Python analizados, {outcome}. No se ejecutó ni escaneó ningún archivo personal.")
        else:
            checks = [
                ("Python", platform.python_version()),
                ("Carpeta de configuración", QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppConfigLocation) or "No definida"),
                ("Espacio disponible en inicio", f"{shutil.disk_usage(Path.home()).free // (1024 ** 2):,} MB"),
            ]
            self.status.setText("Diagnóstico completado:\n" + "\n".join(f"✓ {name}: {value}" for name, value in checks))

    def _backup_directory(self) -> Path:
        """Devuelve el almacenamiento de copias de puenteOS."""
        base = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)
        directory = (Path(base) if base else Path.home() / ".local/share/puenteOS") / "backups"
        directory.mkdir(parents=True, exist_ok=True)
        return directory

    def create_backup(self) -> None:
        """Escribe una copia JSON de ajustes propios, excluyendo PIN y notas."""
        self.settings.sync()
        values = {
            key: self.settings.value(key)
            for key in self.settings.allKeys()
            if key != "login_pin_hash" and not key.startswith("sticky_notes/")
        }
        path = self._backup_directory() / "puenteOS-settings-backup.json"
        try:
            path.write_text(json.dumps(values, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        except OSError as error:
            self.status.setText(f"No se pudo guardar la copia: {error}")
            return
        self.status.setText(f"Copia de ajustes creada: {path}")

    def restore_backup(self) -> None:
        """Restaura claves JSON a QSettings tras confirmación."""
        from PySide6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(
            self, "Restaurar ajustes puenteOS", str(self._backup_directory()), "JSON (*.json)"
        )
        if not path:
            return
        answer = QMessageBox.question(
            self, "Confirmar restauración",
            "Se reemplazarán preferencias de puenteOS, no ajustes del sistema anfitrión. ¿Continuar?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            values = json.loads(Path(path).read_text(encoding="utf-8"))
            if not isinstance(values, dict) or not all(isinstance(key, str) for key in values):
                raise ValueError("El archivo no contiene un mapa de ajustes válido.")
            for key, value in values.items():
                if key != "login_pin_hash" and not key.startswith("sticky_notes/"):
                    self.settings.setValue(key, value)
            self.settings.sync()
            self.status.setText(f"Se restauraron {len(values)} preferencias. Reinicia puenteOS si un cambio visual no se aplica de inmediato.")
        except (OSError, json.JSONDecodeError, ValueError) as error:
            self.status.setText(f"No se pudo restaurar la copia: {error}")

    def _show_volumes(self) -> None:
        """Lista los volúmenes montados en modo de solo lectura."""
        listing = QListWidget()
        for volume in QStorageInfo.mountedVolumes():
            if not volume.isValid():
                continue
            total, free = volume.bytesTotal(), volume.bytesAvailable()
            label = volume.displayName() or volume.rootPath()
            used = max(0, total - free)
            listing.addItem(f"{label} · {used // (1024 ** 3)} GB usados / {total // (1024 ** 3)} GB · {volume.rootPath()}")
        if listing.count() == 0:
            listing.addItem("El sistema no reportó volúmenes legibles.")
        self.body.addWidget(listing)
        note = QLabel("Solo lectura. No hay botones para particionar discos; Mortadelo ya tiene suficientes explosivos.")
        note.setWordWrap(True)
        self.body.addWidget(note)

    def _show_network(self) -> None:
        """Consulta identidad de red local sin sondear dispositivos."""
        try:
            host = socket.gethostname()
            addresses = sorted({entry[4][0] for entry in socket.getaddrinfo(host, None)})
            mode = self.settings.value("network/airplane_mode", False, type=bool)
            self.status.setText(f"Equipo: {host}\nDirecciones locales: {', '.join(addresses) or 'no disponibles'}\nModo avión puenteOS: {'sí' if mode else 'no'}")
        except OSError as error:
            self.status.setText(f"No se pudo consultar la identidad local: {error}")

    def _show_network_map(self) -> None:
        """Muestra el nodo local sin escanear la LAN."""
        self._show_network()
        self.body.addWidget(QLabel(f"Mapa seguro: este equipo ({socket.gethostname()}) → puenteOS → Mortadelo. Sin escaneo de red."))

    def _build_hidden_network(self) -> None:
        """Guarda una red ficticia en el perfil local de puenteOS."""
        name = QLineEdit()
        name.setPlaceholderText("Nombre de la red ficticia")
        button = QPushButton("Guardar red para puenteOS")
        button.clicked.connect(lambda: self._save_network(name.text()))
        saved = QListWidget()
        saved.addItems(self.settings.value("network/saved_networks", [], type=list))
        self.body.addWidget(name)
        self.body.addWidget(button)
        self.body.addWidget(saved)

    def _save_network(self, name: str) -> None:
        normalized = name.strip()
        if not normalized:
            self.status.setText("Escribe un nombre antes de guardarlo.")
            return
        values = self.settings.value("network/saved_networks", [], type=list)
        if normalized not in values:
            values.append(normalized)
            self.settings.setValue("network/saved_networks", values)
        self.status.setText(f"Red ficticia guardada: {normalized}. No se conectó ningún adaptador real.")

    def _build_sound(self) -> None:
        """Ajusta volumen y silencio de efectos propios."""
        enabled = QCheckBox("Sonidos de puenteOS activados")
        enabled.setChecked(self.settings.value("sounds_enabled", True, type=bool))
        enabled.toggled.connect(self._set_sounds_enabled)
        volume = QSlider(Qt.Orientation.Horizontal)
        volume.setRange(0, 100)
        volume.setValue(int(float(self.settings.value("sound_volume", 0.7)) * 100))
        volume.valueChanged.connect(self._set_sound_volume)
        self.body.addWidget(enabled)
        self.body.addWidget(QLabel("Volumen de efectos"))
        self.body.addWidget(volume)
        self.status.setText("Solo afecta a sonidos reproducidos por puenteOS.")

    def _set_sounds_enabled(self, enabled: bool) -> None:
        self.settings.setValue("sounds_enabled", enabled)
        self.settings.sync()

    def _set_sound_volume(self, value: int) -> None:
        self.settings.setValue("sound_volume", value / 100)
        from audio.sound_manager import SoundManager
        SoundManager().set_volume(value / 100)

    def _show_services(self) -> None:
        """Administra estados de servicios ficticios exclusivamente en QSettings."""
        from PySide6.QtWidgets import QTableWidget, QTableWidgetItem
        services = (
            ("Gestor de escritorio puenteOS", "shell"),
            ("Centro de notificaciones", "notifications"),
            ("Frodo Security Service", "frodo"),
            ("Actualizador de la TIA", "updates"),
        )
        table = QTableWidget(len(services), 2)
        table.setHorizontalHeaderLabels(["Servicio simulado", "Activo"])
        for row, (name, key) in enumerate(services):
            table.setItem(row, 0, QTableWidgetItem(name))
            state = QTableWidgetItem()
            state.setFlags(state.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            checked = self.settings.value(f"services/{key}", row < 2, type=bool)
            state.setCheckState(Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
            state.setData(Qt.ItemDataRole.UserRole, key)
            table.setItem(row, 1, state)
        table.itemChanged.connect(self._save_service_state)
        self.body.addWidget(table)
        self.body.addWidget(QLabel("Los cambios solo alteran la simulación; no inician ni detienen servicios Linux/Windows."))

    def _save_service_state(self, item: Any) -> None:
        if item.column() == 1:
            self.settings.setValue(f"services/{item.data(Qt.ItemDataRole.UserRole)}",
                                   item.checkState() == Qt.CheckState.Checked)

    def _show_printers(self) -> None:
        """Enumera colas de impresión mediante el backend Qt si existe."""
        listing = QListWidget()
        try:
            from PySide6.QtPrintSupport import QPrinterInfo
            printers = QPrinterInfo.availablePrinters()
            listing.addItems([f"{printer.printerName()} · {'predeterminada' if printer.isDefault() else 'disponible'}" for printer in printers])
        except ImportError:
            printers = []
        if listing.count() == 0:
            listing.addItem("No hay impresoras disponibles o Qt PrintSupport no está instalado.")
        self.body.addWidget(listing)
        self.body.addWidget(QLabel("Este panel solo enumera impresoras; no envía trabajos automáticamente."))

    def _show_app_catalog(self) -> None:
        """Lista el catálogo interno de aplicaciones instaladas."""
        from data.apps_registry import APPS_REGISTRY
        listing = QListWidget()
        for app_id, (name, _icon) in sorted(APPS_REGISTRY.items(), key=lambda item: item[1][0].casefold()):
            listing.addItem(f"{name} · {app_id} · incluido en puenteOS")
        self.body.addWidget(listing)
        self.body.addWidget(QLabel("La desinstalación está bloqueada para no romper el escritorio. Sí, incluso Frodo."))
