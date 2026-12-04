"""Visor de imágenes básico con zoom y navegación."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFileDialog, QLabel, QListWidget, QListWidgetItem, QSplitter,
)

from apps.base_app import AppWindow


class ImageViewerApp(AppWindow):
    """Muestra imágenes y permite ampliar mediante la rueda."""

    def __init__(self) -> None:
        super().__init__("Mapa de la TIA", 900, 600)
        splitter = QSplitter()
        self.thumbnails = QListWidget()
        self.thumbnails.setFixedWidth(180)
        self.thumbnails.itemClicked.connect(self.load_thumbnail)
        self.image = QLabel()
        self.image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image.setMinimumSize(1, 1)
        splitter.addWidget(self.thumbnails)
        splitter.addWidget(self.image)
        self.set_app_widget(splitter)
        self.zoom = 1.0
        self.pixmap: QPixmap | None = None
        self.load_directory()

    def load_directory(self) -> None:
        """Carga miniaturas desde la carpeta Pictures si existe."""
        for path in list((Path.home() / "Pictures").glob("*"))[:100]:
            if path.suffix.lower() in (".png", ".jpg", ".jpeg", ".bmp", ".gif"):
                item = QListWidgetItem(path.name)
                item.setData(Qt.ItemDataRole.UserRole, str(path))
                self.thumbnails.addItem(item)

    def load_thumbnail(self, item: QListWidgetItem) -> None:
        """Carga la imagen seleccionada."""
        path = item.data(Qt.ItemDataRole.UserRole)
        self.pixmap = QPixmap(path)
        self.show_scaled()

    def show_scaled(self) -> None:
        """Redimensiona manteniendo la relación de aspecto."""
        if self.pixmap:
            size = self.image.size()
            self.image.setPixmap(self.pixmap.scaled(
                int(size.width() * self.zoom), int(size.height() * self.zoom),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))

    def wheelEvent(self, event: object) -> None:
        """Amplía o reduce con la rueda del ratón."""
        angle = getattr(event, "angleDelta", lambda: None)()
        if angle:
            self.zoom *= 1.1 if angle.y() > 0 else 0.9
            self.zoom = min(5.0, max(0.2, self.zoom))
            self.show_scaled()
