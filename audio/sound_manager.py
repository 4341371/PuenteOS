"""Gestor básico de sonidos mediante QSoundEffect."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSettings, QUrl
from PySide6.QtMultimedia import QSoundEffect


class SoundManager:
    """Singleton que carga WAV disponibles y ofrece reproducción segura."""

    _instance: "SoundManager | None" = None

    def __new__(cls) -> "SoundManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.effects = {}
            cls._instance.master_volume = float(
                QSettings("puenteOS", "MortadeloSins").value("sound_volume", 0.7)
            )
            cls._instance.load()
        return cls._instance

    def load(self) -> None:
        """Carga los archivos de sonido conocidos si existen."""
        base = Path(__file__).resolve().parents[1] / "assets" / "sounds"
        names = ("explosion", "maldito_sea", "ja", "puf", "campana_tia")
        for name in names:
            path = base / f"{name}.wav"
            if path.exists():
                effect = QSoundEffect()
                effect.setSource(QUrl.fromLocalFile(str(path)))
                self.effects[name] = effect

    def play(self, name: str, volume: float = 0.7) -> None:
        """Reproduce un sonido si está habilitado y disponible."""
        settings = QSettings("puenteOS", "MortadeloSins")
        if not settings.value("sounds_enabled", True, type=bool):
            return
        effect = self.effects.get(name)
        if effect:
            effect.setVolume(min(1.0, max(0.0, volume * self.master_volume)))
            effect.play()

    def set_enabled(self, enabled: bool) -> None:
        """Actualiza la preferencia global de sonido."""
        QSettings("puenteOS", "MortadeloSins").setValue("sounds_enabled", enabled)

    def set_volume(self, volume: float) -> None:
        """Ajusta los efectos cargados."""
        self.master_volume = min(1.0, max(0.0, volume))
        QSettings("puenteOS", "MortadeloSins").setValue("sound_volume", self.master_volume)
        for effect in self.effects.values():
            effect.setVolume(self.master_volume)
