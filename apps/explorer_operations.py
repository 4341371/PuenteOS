"""Operaciones seguras de selección y archivos del explorador."""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path
from typing import Any

from PySide6.QtCore import QFileInfo, QSettings, Qt
from PySide6.QtWidgets import QInputDialog, QMenu, QMessageBox


class ExplorerOperationsMixin:
    """Selección, papelera reversible, portapapeles y propiedades."""

    def selected_paths(self) -> list[Path]:
        """Devuelve rutas seleccionadas sin duplicar columnas de detalles."""
        view = self.views.currentWidget()
        return [Path(self.model.filePath(index))
                for index in view.selectionModel().selectedRows(0)]

    def delete_selected(self) -> None:
        """Mueve elementos seleccionados a la papelera recuperable."""
        trash = self.trash_path()
        settings = QSettings("puenteOS", "MortadeloSins")
        for source in self.selected_paths():
            if source == trash or trash in source.parents:
                continue
            destination = trash / source.name
            suffix = 1
            while destination.exists():
                destination = trash / f"{source.stem} ({suffix}){source.suffix}"
                suffix += 1
            try:
                shutil.move(str(source), str(destination))
                settings.setValue(f"trash_origins/{destination.name}", str(source))
                self.undo_entries.append((destination, source))
            except (OSError, shutil.Error) as error:
                QMessageBox.warning(self, "No se pudo mover", str(error))
        self.refresh()

    def restore_selected(self) -> None:
        """Restaura elementos sin sobrescribir una ruta existente."""
        settings = QSettings("puenteOS", "MortadeloSins")
        for source in self.selected_paths():
            original = settings.value(f"trash_origins/{source.name}", "")
            if not original:
                continue
            destination = Path(original)
            if destination.exists():
                QMessageBox.warning(self, "Restauración cancelada", "Ya existe un archivo con ese nombre. Nada se ha sobrescrito.")
                continue
            try:
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(source), str(destination))
                settings.remove(f"trash_origins/{source.name}")
                self.undo_entries.append((destination, source))
            except (OSError, shutil.Error) as error:
                QMessageBox.warning(self, "No se pudo restaurar", str(error))
        self.refresh()

    def rename_selected(self) -> None:
        """Renombra el elemento seleccionado con F2."""
        paths = self.selected_paths()
        if not paths:
            return
        source = paths[0]
        name, accepted = QInputDialog.getText(self, "Cambiar nombre", "Nuevo nombre:", text=source.name)
        if accepted and name.strip():
            try:
                source.rename(source.with_name(name.strip()))
                self.refresh()
            except OSError as error:
                QMessageBox.warning(self, "No se pudo renombrar", str(error))

    def copy_selected(self, *, cut: bool) -> None:
        """Guarda una selección interna para copiar o cortar."""
        self.clipboard_paths = self.selected_paths()
        self.clipboard_cut = cut

    def paste_items(self) -> None:
        """Pega la selección sin sobrescribir elementos existentes."""
        for source in self.clipboard_paths:
            destination = Path(self.current_path) / source.name
            if destination.exists():
                QMessageBox.information(self, "Pegar", f"{destination.name} ya existe; no se sobrescribió.")
                continue
            try:
                if self.clipboard_cut:
                    shutil.move(str(source), str(destination))
                    self.undo_entries.append((destination, source))
                elif source.is_dir():
                    shutil.copytree(source, destination)
                else:
                    shutil.copy2(source, destination)
            except (OSError, shutil.Error) as error:
                QMessageBox.warning(self, "No se pudo pegar", str(error))
        if self.clipboard_cut:
            self.clipboard_paths.clear()
            self.clipboard_cut = False
        self.refresh()

    def show_properties(self) -> None:
        """Muestra propiedades sin modificar atributos del sistema."""
        paths = self.selected_paths()
        if not paths:
            return
        path = paths[0]
        info = QFileInfo(str(path))
        QMessageBox.information(
            self, "Propiedades", f"Nombre: {path.name}\nUbicación: {path.parent}\n"
            f"Tipo: {info.suffix() or 'carpeta'}\nTamaño: {info.size():,} bytes\n"
            f"Modificado: {info.lastModified().toString('yyyy-MM-dd HH:mm')}\n"
            "El atributo ‘inmunidad a Mortadelo’ aún está en desarrollo."
        )

    def compress_selected(self) -> None:
        """Crea un ZIP junto al elemento sin sobrescribir el destino."""
        paths = self.selected_paths()
        if not paths:
            return
        source = paths[0]
        destination = Path(self.current_path) / f"{source.name}.zip"
        suffix = 1
        while destination.exists():
            destination = Path(self.current_path) / f"{source.name} ({suffix}).zip"
            suffix += 1
        try:
            with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
                if source.is_dir():
                    for child in source.rglob("*"):
                        if child.is_file():
                            archive.write(child, child.relative_to(source.parent))
                else:
                    archive.write(source, source.name)
        except (OSError, zipfile.BadZipFile) as error:
            QMessageBox.warning(self, "No se pudo comprimir", str(error))
        self.refresh()

    def show_context_menu(self, position: Any) -> None:
        """Muestra acciones contextuales seguras para archivos y carpetas."""
        view = self.views.currentWidget()
        index = view.indexAt(position)
        menu = QMenu(self)
        if index.isValid():
            menu.addAction("Abrir", lambda: self.open_item(index))
            menu.addAction("Vista previa", lambda: self.preview_index(index))
        menu.addSeparator()
        menu.addAction("Nueva carpeta", self.new_folder)
        menu.addAction("Copiar", lambda: self.copy_selected(cut=False))
        menu.addAction("Cortar", lambda: self.copy_selected(cut=True))
        menu.addAction("Pegar", self.paste_items)
        menu.addAction("Cambiar nombre…", self.rename_selected)
        menu.addAction("Mover a Papelera", self.delete_selected)
        menu.addAction("Comprimir en ZIP", self.compress_selected)
        if Path(self.current_path) == self.trash_path():
            menu.addAction("Restaurar", self.restore_selected)
        menu.addAction("Propiedades", self.show_properties)
        menu.exec(view.mapToGlobal(position))

    def undo_last(self) -> None:
        """Deshace el último movimiento si el destino sigue libre."""
        if not self.undo_entries:
            return
        source, destination = self.undo_entries.pop()
        if not source.exists() or destination.exists():
            QMessageBox.information(self, "Deshacer", "No se puede deshacer sin sobrescribir nada.")
            return
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(destination))
            QSettings("puenteOS", "MortadeloSins").remove(f"trash_origins/{source.name}")
            self.refresh()
        except (OSError, shutil.Error) as error:
            QMessageBox.warning(self, "Deshacer", str(error))

    def keyPressEvent(self, event: Any) -> None:
        """Implementa atajos del explorador con borrado siempre reversible."""
        key, modifiers = event.key(), event.modifiers()
        if key == Qt.Key.Key_Delete:
            self.delete_selected()
        elif key == Qt.Key.Key_F2:
            self.rename_selected()
        elif key == Qt.Key.Key_F3:
            self.search.setFocus()
        elif key == Qt.Key.Key_F5:
            self.refresh()
        elif key == Qt.Key.Key_N and modifiers & Qt.KeyboardModifier.ControlModifier and modifiers & Qt.KeyboardModifier.ShiftModifier:
            self.new_folder()
        elif key == Qt.Key.Key_C and modifiers & Qt.KeyboardModifier.ControlModifier:
            self.copy_selected(cut=False)
        elif key == Qt.Key.Key_X and modifiers & Qt.KeyboardModifier.ControlModifier:
            self.copy_selected(cut=True)
        elif key == Qt.Key.Key_V and modifiers & Qt.KeyboardModifier.ControlModifier:
            self.paste_items()
        elif key == Qt.Key.Key_Z and modifiers & Qt.KeyboardModifier.ControlModifier:
            self.undo_last()
        elif key == Qt.Key.Key_A and modifiers & Qt.KeyboardModifier.ControlModifier:
            self.views.currentWidget().selectAll()
        else:
            super().keyPressEvent(event)
