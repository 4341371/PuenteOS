"""Navegación, bibliotecas y vistas del explorador."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from PySide6.QtCore import QFileInfo, QModelIndex, QSettings, QStandardPaths, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QPixmap
from PySide6.QtWidgets import QInputDialog, QListWidgetItem, QMessageBox, QMenu


class ExplorerNavigationMixin:
    """Comportamientos de ubicación, búsqueda y vista previa."""

    @staticmethod
    def trash_path() -> Path:
        """Devuelve la papelera privada de puenteOS dentro de datos de usuario."""
        base = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)
        root = Path(base) if base else Path.home() / ".local" / "share" / "puenteOS"
        path = root / "Trash"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def _populate_quick_access(self) -> None:
        """Añade bibliotecas conocidas y ubicaciones fijadas."""
        locations = (
            ("Inicio", str(Path.home())),
            ("Documentos de la vergüenza", QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DocumentsLocation)),
            ("Imágenes de Frodo", QStandardPaths.writableLocation(QStandardPaths.StandardLocation.PicturesLocation)),
            ("Música de explosiones", QStandardPaths.writableLocation(QStandardPaths.StandardLocation.MusicLocation)),
            ("Vídeos de caídas", QStandardPaths.writableLocation(QStandardPaths.StandardLocation.MoviesLocation)),
            ("Descargas", str(Path.home() / "Downloads")),
            ("Equipo", os.path.abspath(os.sep)),
            ("Papelera de puenteOS", str(self.trash_path())),
        )
        pinned = QSettings("puenteOS", "MortadeloSins").value("explorer/pinned_folders", [], type=list)
        locations += tuple((f"📌 {Path(path).name}", path) for path in pinned)
        for label, location in locations:
            if location:
                item = QListWidgetItem(label)
                item.setData(Qt.ItemDataRole.UserRole, location)
                self.quick_access.addItem(item)

    def open_quick_location(self, item: QListWidgetItem) -> None:
        """Abre una biblioteca seleccionada."""
        self.navigate(str(item.data(Qt.ItemDataRole.UserRole)))

    def show_quick_context(self, position: Any) -> None:
        """Permite fijar la carpeta actual en Acceso rápido."""
        menu = QMenu(self)
        menu.addAction("Fijar carpeta actual", self.pin_current_folder)
        menu.addAction("Quitar elemento fijado", self.unpin_selected_folder)
        menu.exec(self.quick_access.mapToGlobal(position))

    def pin_current_folder(self) -> None:
        """Añade la ruta actual a la lista rápida persistente."""
        settings = QSettings("puenteOS", "MortadeloSins")
        pinned = settings.value("explorer/pinned_folders", [], type=list)
        if self.current_path not in pinned:
            settings.setValue("explorer/pinned_folders", [*pinned, self.current_path])
            self.quick_access.clear()
            self._populate_quick_access()

    def unpin_selected_folder(self) -> None:
        """Quita una ruta fijada, sin tocar la carpeta real."""
        item = self.quick_access.currentItem()
        if item is None or not item.text().startswith("📌"):
            return
        path = str(item.data(Qt.ItemDataRole.UserRole))
        settings = QSettings("puenteOS", "MortadeloSins")
        pinned = settings.value("explorer/pinned_folders", [], type=list)
        settings.setValue("explorer/pinned_folders", [entry for entry in pinned if entry != path])
        self.quick_access.clear()
        self._populate_quick_access()

    def navigate(self, path: str, *, remember: bool = True) -> None:
        """Cambia carpeta y guarda el historial de atrás/adelante."""
        candidate = Path(path).expanduser()
        if not candidate.is_dir():
            self.address.setStyleSheet("border:1px solid #bd4a3b;")
            self.address.setToolTip("Esa ruta no existe. Frodo quizá la escondió.")
            return
        normalized = str(candidate.resolve())
        if remember and normalized != self.current_path:
            self.back_history.append(self.current_path)
            self.forward_history.clear()
        self.current_path = normalized
        index = self.model.index(normalized)
        if not index.isValid():
            self.model.setRootPath(normalized)
            index = self.model.index(normalized)
        self.icons.setRootIndex(index)
        self.details.setRootIndex(index)
        self.tree.setCurrentIndex(index)
        self.address.setText(normalized)
        self.address.setStyleSheet("")
        self.back_action.setEnabled(bool(self.back_history))
        self.forward_action.setEnabled(bool(self.forward_history))
        self.update_status()

    def navigate_address(self) -> None:
        """Abre la ruta completa escrita en la barra de dirección."""
        self.navigate(self.address.text())

    def navigate_index(self, index: QModelIndex) -> None:
        """Navega a una carpeta elegida en el árbol lateral."""
        path = self.model.filePath(index)
        if os.path.isdir(path):
            self.navigate(path)

    def go_back(self) -> None:
        """Vuelve a la carpeta anterior."""
        if self.back_history:
            self.forward_history.append(self.current_path)
            self.navigate(self.back_history.pop(), remember=False)

    def go_forward(self) -> None:
        """Avanza en el historial de carpetas."""
        if self.forward_history:
            self.back_history.append(self.current_path)
            self.navigate(self.forward_history.pop(), remember=False)

    def go_up(self) -> None:
        """Sube un nivel en el disco."""
        parent = str(Path(self.current_path).parent)
        if parent != self.current_path:
            self.navigate(parent)

    def apply_search(self, query: str) -> None:
        """Filtra nombres en vivo dentro de la carpeta actual."""
        self.model.setNameFilters([f"*{query.strip()}*"] if query.strip() else [])
        self.update_status()

    def refresh(self) -> None:
        """Actualiza el modelo sin reiniciar la aplicación."""
        self.model.setRootPath(self.current_path)
        self.navigate(self.current_path, remember=False)

    def new_folder(self) -> None:
        """Crea una carpeta en la ubicación actual."""
        name, accepted = QInputDialog.getText(self, "Nueva carpeta", "Nombre (sin explosivos):", text="Nueva carpeta")
        if accepted and name.strip():
            try:
                (Path(self.current_path) / name.strip()).mkdir()
            except OSError as error:
                QMessageBox.warning(self, "No se pudo crear", str(error))
            self.refresh()

    def toggle_view(self) -> None:
        """Alterna entre iconos y detalles."""
        self.views.setCurrentWidget(self.details if self.views.currentWidget() is self.icons else self.icons)

    def open_item(self, index: QModelIndex) -> None:
        """Abre carpetas dentro del explorador y archivos con su app asociada."""
        path = Path(self.model.filePath(index))
        if path.is_dir():
            self.navigate(str(path))
        else:
            self._remember_file(path)
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def preview_index(self, index: QModelIndex) -> None:
        """Actualiza imagen, texto y propiedades del elemento seleccionado."""
        path = Path(self.model.filePath(index))
        if not path.exists():
            return
        info = QFileInfo(str(path))
        self.preview_text.clear()
        self.preview_image.setPixmap(QPixmap())
        image_extensions = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"}
        if path.is_file() and path.suffix.lower() in image_extensions:
            pixmap = QPixmap(str(path))
            if not pixmap.isNull():
                self.preview_image.setPixmap(pixmap.scaled(
                    self.preview_image.size(), Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                ))
        elif path.is_file() and info.size() <= 100_000:
            try:
                self.preview_text.setPlainText(path.read_text(encoding="utf-8")[:5000])
            except (OSError, UnicodeDecodeError):
                self.preview_text.setPlainText("Vista previa no disponible. El archivo guarda sus secretos.")
        self.details_label.setText(
            f"{path.name}\nTipo: {info.suffix() or 'carpeta'} · Tamaño: {info.size():,} bytes\n"
            f"Modificado: {info.lastModified().toString('yyyy-MM-dd HH:mm')}\n{path.parent}"
        )
        if path.is_file():
            self._remember_file(path)

    def _remember_file(self, path: Path) -> None:
        """Mantiene una lista corta de recientes para las Jump Lists."""
        settings = QSettings("puenteOS", "MortadeloSins")
        key = "recent_files/explorer"
        recent = settings.value(key, [], type=list)
        normalized = str(path.resolve())
        settings.setValue(key, [normalized, *(item for item in recent if item != normalized)][:8])

    def update_status(self) -> None:
        """Actualiza ruta y cantidad de elementos de la carpeta."""
        count = self.model.rowCount(self.model.index(self.current_path))
        self.status.setText(f"{count} elemento(s) · {self.current_path} · La TIA no se hace responsable de las subcarpetas.")
