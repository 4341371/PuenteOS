"""Reproductor multimedia con PySide6 Multimedia."""

from __future__ import annotations

from PySide6.QtCore import QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import (
    QFileDialog, QLabel, QListWidget, QPushButton, QSlider, QVBoxLayout,
)

from apps.base_app import AppWindow


class MediaPlayerApp(AppWindow):
    """Reproduce audio y vídeo admitido por el sistema."""

    def __init__(self) -> None:
        super().__init__("Reproductor Explosivo", 720, 480)
        widget = QListWidget()
        widget.addItem("Añade medios con el botón Abrir")
        self.playlist = widget
        self.open_button = QPushButton("Abrir")
        self.open_button.clicked.connect(self.open_media)
        self.play_button = QPushButton("▶")
        self.play_button.clicked.connect(self.toggle_play)
        self.volume = QSlider()
        self.volume.setRange(0, 100)
        self.volume.setValue(70)

        self.player = QMediaPlayer()
        self.audio = QAudioOutput()
        self.player.setAudioOutput(self.audio)
        self.volume.valueChanged.connect(lambda value: self.audio.setVolume(value / 100))

        layout = QVBoxLayout()
        layout.addWidget(widget)
        layout.addWidget(self.open_button)
        layout.addWidget(self.play_button)
        layout.addWidget(QLabel("Volumen"))
        layout.addWidget(self.volume)
        container = widget.parentWidget()
        from PySide6.QtWidgets import QWidget
        panel = QWidget()
        panel.setLayout(layout)
        self.set_app_widget(panel)

    def open_media(self) -> None:
        """Carga un archivo multimedia seleccionado."""
        path, _ = QFileDialog.getOpenFileName(self, "Abrir multimedia", "")
        if path:
            self.player.setSource(QUrl.fromLocalFile(path))
            self.playlist.clear()
            self.playlist.addItem(path)

    def toggle_play(self) -> None:
        """Alterna reproducción y pausa."""
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        else:
            self.player.play()
