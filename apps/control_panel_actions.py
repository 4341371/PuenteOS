"""Diálogos de acciones del Panel de control de puenteOS."""

from __future__ import annotations

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import (
    QCheckBox, QDialog, QDialogButtonBox, QLabel, QPushButton, QVBoxLayout, QWidget,
)

from apps.control_panel_appearance import ControlActionAppearance
from apps.control_panel_workflows import ControlActionWorkflows


class ControlActionDialog(ControlActionWorkflows, ControlActionAppearance, QDialog):
    """Interfaz funcional local; las acciones administrativas son simuladas."""

    STATE_KEYS = {
        "Firewall": "security/firewall_enabled",
        "Modo avión": "network/airplane_mode",
        "Grupo Hogar": "network/homegroup_enabled",
        "Escritorio remoto": "network/remote_desktop_enabled",
        "Control parental (simulado)": "users/parental_controls",
        "UAC": "security/uac_enabled",
    }

    def __init__(self, parent: QWidget, action: str) -> None:
        super().__init__(parent)
        self.action = action
        self.settings = QSettings("puenteOS", "MortadeloSins")
        self.setWindowTitle(action)
        self.resize(540, 420)
        outer = QVBoxLayout(self)
        outer.addWidget(QLabel(self._description(action)))
        self.body = QVBoxLayout()
        outer.addLayout(self.body, 1)
        self.status = QLabel()
        self.status.setObjectName("controlActionStatus")
        self.status.setWordWrap(True)
        outer.addWidget(self.status)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        outer.addWidget(buttons)
        self._build_action()

    @staticmethod
    def _description(action: str) -> str:
        """Explica el alcance seguro de cada acción."""
        messages = {
            "Windows Update": "Comprueba el estado de actualizaciones de puenteOS. No instala nada en el equipo anfitrión.",
            "Firewall": "Interruptor demostrativo de puenteOS. No cambia el firewall real del sistema.",
            "Copia de seguridad": "Guarda una copia restaurable de los ajustes propios de puenteOS.",
            "Restaurar sistema": "Crea o restaura un punto de configuración de puenteOS; no modifica Linux/Windows.",
            "Administración de discos": "Consulta volúmenes montados en modo solo lectura. Aquí no se particiona nada.",
            "Defender": "Revisa la instalación de puenteOS, no actúa como antivirus del anfitrión.",
            "UAC": "Activa o desactiva avisos de confirmación simulados dentro de puenteOS.",
            "Solucionador de problemas": "Comprueba recursos y configuración sin reparar el sistema anfitrión.",
            "Estado de red": "Consulta la identidad de red que el sistema anfitrión expone a Python.",
            "Modo avión": "Desconecta solo la red ficticia de puenteOS; no apaga adaptadores reales.",
            "Mapa de red": "Muestra el nombre local del equipo sin escanear la red.",
            "Grupo Hogar": "Configura un grupo ficticio de intercambio dentro de puenteOS.",
            "Escritorio remoto": "Preferencia simulada: no abre puertos ni acepta conexiones de red.",
            "Red oculta": "Añade una red guardada solo al perfil local de puenteOS.",
            "Sonido": "Ajusta el volumen y silencio de los efectos propios de puenteOS.",
            "Impresoras y escáneres": "Enumera impresoras disponibles; no envía trabajos automáticamente.",
            "Aplicaciones instaladas": "Consulta el catálogo incluido en puenteOS.",
            "Programas predeterminados": "Abre destinos con asociaciones del host, solo cuando lo pidas.",
            "Mortadelo Sins": "Selecciona el perfil activo dentro de la simulación.",
            "Invitado de la TIA": "Activa el perfil ficticio de invitado sin crear cuentas del sistema.",
            "Temas": "Selecciona un modo visual limitado a la aplicación.",
            "Fondo de escritorio": "Abre ajustes del wallpaper de puenteOS.",
            "Pantalla": "Consulta resolución y pantallas sin alterar el host.",
            "Fuentes": "Cambia la fuente de widgets de puenteOS solamente.",
            "Texto grande": "Escala tipográfica local para mejorar legibilidad.",
        }
        return messages.get(action, f"{action}: ajuste local de puenteOS. No se modificarán servicios del sistema anfitrión.")

    def _build_action(self) -> None:
        """Construye controles propios según la acción elegida."""
        if self.action in self.STATE_KEYS:
            self._build_toggle(self.STATE_KEYS[self.action])
        elif self.action in {"Windows Update", "Defender", "Solucionador de problemas"}:
            labels = {"Windows Update": "Buscar actualizaciones",
                      "Defender": "Analizar instalación de puenteOS",
                      "Solucionador de problemas": "Ejecutar diagnóstico"}
            button = QPushButton(labels[self.action])
            button.clicked.connect(self._run_check)
            self.body.addWidget(button)
        elif self.action in {"Copia de seguridad", "Restaurar sistema"}:
            self.body.addWidget(QLabel("La copia contiene preferencias de QSettings; excluye hash PIN y notas privadas."))
            make_backup = QPushButton("Crear copia ahora")
            make_backup.clicked.connect(self.create_backup)
            restore = QPushButton("Restaurar copia…")
            restore.clicked.connect(self.restore_backup)
            self.body.addWidget(make_backup)
            self.body.addWidget(restore)
        elif self.action == "Administración de discos":
            self._show_volumes()
        elif self.action == "Estado de red":
            self._show_network()
        elif self.action == "Mapa de red":
            self._show_network_map()
        elif self.action == "Red oculta":
            self._build_hidden_network()
        elif self.action == "Sonido":
            self._build_sound()
        elif self.action == "Impresoras y escáneres":
            self._show_printers()
        elif self.action == "Aplicaciones instaladas":
            self._show_app_catalog()
        elif self.action == "Servicios":
            self._show_services()
        elif self.action == "Programas predeterminados":
            self._show_defaults()
        elif self.action in {"Mortadelo Sins", "Invitado de la TIA"}:
            self._build_user_profile()
        elif self.action in {"Temas", "Fondo de escritorio"}:
            self._build_theme()
        elif self.action == "Pantalla":
            self._show_displays()
        elif self.action == "Fuentes":
            choose = QPushButton("Elegir fuente para puenteOS…")
            choose.clicked.connect(self._choose_font)
            self.body.addWidget(choose)
        elif self.action == "Texto grande":
            self._build_large_text()
        else:
            self._show_generic_status()

    def _build_toggle(self, key: str) -> None:
        """Guarda una preferencia simulada de encendido/apagado."""
        control = QCheckBox("Activar dentro de puenteOS")
        control.setChecked(self.settings.value(key, True, type=bool))
        control.toggled.connect(lambda checked: self._save_toggle(key, checked))
        self.body.addWidget(control)
        self.status.setText("Estado guardado solo en la simulación.")

    def _save_toggle(self, key: str, checked: bool) -> None:
        self.settings.setValue(key, checked)
        self.settings.sync()
        self.status.setText("Activado." if checked else "Desactivado. La TIA ha tomado nota.")

    def _show_generic_status(self) -> None:
        """Aclara que la opción no administra componentes del anfitrión."""
        self.status.setText("Esta acción está limitada a puenteOS; no cambia cuentas, red ni servicios del sistema anfitrión.")
