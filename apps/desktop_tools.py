"""Herramientas de captura, accesibilidad y caracteres para puenteOS."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QSize, QTimer, Qt
from PySide6.QtGui import QGuiApplication, QKeyEvent, QPixmap
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QGridLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QSlider, QSpinBox, QVBoxLayout, QWidget,
)

from apps.base_app import AppWindow


class SnippingToolApp(AppWindow):
    """Captura manualmente una imagen de pantalla, la recorta y la exporta."""

    def __init__(self) -> None:
        super().__init__("Recortes · evidencia para la TIA", 700, 500)
        panel = QWidget()
        layout = QVBoxLayout(panel)
        self.preview = QLabel("Sin captura. Pulsa solo cuando estés listo.")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setMinimumSize(420, 260)
        capture = QPushButton("Capturar pantalla")
        capture.clicked.connect(lambda: QTimer.singleShot(180, self.capture_screen))
        save = QPushButton("Guardar recorte…")
        save.clicked.connect(self.save_capture)
        copy = QPushButton("Copiar al portapapeles")
        copy.clicked.connect(self.copy_capture)
        self.x_spin, self.y_spin, self.width_box, self.height_box = (QSpinBox() for _ in range(4))
        for spin in (self.x_spin, self.y_spin, self.width_box, self.height_box):
            spin.setRange(0, 10000)
        self.width_box.setValue(640)
        self.height_box.setValue(480)
        crop = QPushButton("Aplicar recorte")
        crop.clicked.connect(self.crop_capture)
        controls = QGridLayout()
        for index, (label, widget) in enumerate((
            ("X", self.x_spin), ("Y", self.y_spin), ("Ancho", self.width_box), ("Alto", self.height_box)
        )):
            controls.addWidget(QLabel(label), 0, index * 2)
            controls.addWidget(widget, 0, index * 2 + 1)
        controls.addWidget(crop, 0, 8)
        layout.addWidget(self.preview, 1)
        layout.addLayout(controls)
        layout.addWidget(capture)
        layout.addWidget(save)
        layout.addWidget(copy)
        self.set_app_widget(panel)
        self.capture = QPixmap()

    def capture_screen(self) -> None:
        """Captura la pantalla bajo una acción explícita del usuario."""
        screen = QGuiApplication.primaryScreen()
        if screen is None:
            return
        self.hide()
        self.capture = screen.grabWindow(0)
        self.showNormal()
        self.preview.setPixmap(self.capture.scaled(
            self.preview.size(), Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        ))
        self.width_box.setValue(self.capture.width())
        self.height_box.setValue(self.capture.height())

    def crop_capture(self) -> None:
        """Recorta dentro de los límites de la captura actual."""
        if self.capture.isNull():
            return
        x = min(self.x_spin.value(), self.capture.width() - 1)
        y = min(self.y_spin.value(), self.capture.height() - 1)
        width = min(self.width_box.value(), self.capture.width() - x)
        height = min(self.height_box.value(), self.capture.height() - y)
        if width > 0 and height > 0:
            self.capture = self.capture.copy(x, y, width, height)
            self.preview.setPixmap(self.capture.scaled(
                self.preview.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))

    def save_capture(self) -> None:
        """Guarda una captura solo a petición del usuario."""
        if self.capture.isNull():
            return
        path, _ = QFileDialog.getSaveFileName(self, "Guardar recorte", "recorte.png", "PNG (*.png);;JPG (*.jpg)")
        if path:
            self.capture.save(path)

    def copy_capture(self) -> None:
        """Copia la captura al portapapeles local."""
        if not self.capture.isNull():
            QApplication.clipboard().setPixmap(self.capture)


class CharacterMapApp(AppWindow):
    """Selector de caracteres Unicode."""

    def __init__(self) -> None:
        super().__init__("Mapa de caracteres · glifos bajo vigilancia", 560, 440)
        panel = QWidget()
        layout = QVBoxLayout(panel)
        self.selected = QLabel("Elige un carácter")
        self.selected.setStyleSheet("font-size:30pt;")
        grid = QGridLayout()
        self.characters = [chr(code) for code in range(0x2500, 0x2540)]
        for index, character in enumerate(self.characters):
            button = QPushButton(character)
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.clicked.connect(lambda _, value=character: self.select(value))
            grid.addWidget(button, index // 8, index % 8)
        self.copy_button = QPushButton("Copiar carácter")
        self.copy_button.clicked.connect(self.copy_character)
        layout.addWidget(self.selected)
        layout.addLayout(grid)
        layout.addWidget(self.copy_button)
        self.set_app_widget(panel)
        self.character = ""

    def select(self, character: str) -> None:
        """Actualiza el carácter seleccionado."""
        self.character = character
        self.selected.setText(f"{character} · U+{ord(character):04X}")

    def copy_character(self) -> None:
        """Copia el carácter al portapapeles."""
        if self.character:
            QApplication.clipboard().setText(self.character)


class ScreenMagnifierApp(AppWindow):
    """Amplía una captura estática de pantalla con zoom ajustable."""

    def __init__(self) -> None:
        super().__init__("Lupa · Frodo no se hará más visible", 700, 520)
        panel = QWidget()
        layout = QVBoxLayout(panel)
        self.image = QLabel("Pulsa Capturar para iniciar la lupa.")
        self.image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image.setMinimumSize(500, 360)
        self.zoom = QSlider(Qt.Orientation.Horizontal)
        self.zoom.setRange(100, 400)
        self.zoom.setValue(200)
        self.zoom.valueChanged.connect(self.render_zoom)
        capture = QPushButton("Capturar pantalla")
        capture.clicked.connect(self.capture_screen)
        layout.addWidget(self.image, 1)
        layout.addWidget(QLabel("Ampliación"))
        layout.addWidget(self.zoom)
        layout.addWidget(capture)
        self.set_app_widget(panel)
        self.original = QPixmap()

    def capture_screen(self) -> None:
        """Toma una captura cuando el usuario pulsa el botón."""
        screen = QGuiApplication.primaryScreen()
        if screen is not None:
            self.original = screen.grabWindow(0)
            self.render_zoom()

    def render_zoom(self) -> None:
        """Redimensiona la imagen estática según el nivel elegido."""
        if not self.original.isNull():
            factor = self.zoom.value() / 100
            size = QSize(int(self.image.width() * factor), int(self.image.height() * factor))
            self.image.setPixmap(self.original.scaled(
                size, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))


class OnScreenKeyboardApp(AppWindow):
    """Teclado virtual que escribe en el último campo enfocado de puenteOS."""

    def __init__(self) -> None:
        super().__init__("Teclado en pantalla · tecla por tecla", 570, 300)
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.addWidget(QLabel("Pulsa una tecla; la TIA no registra lo que escribes."))
        grid = QGridLayout()
        keys = ("1 2 3 4 5 6 7 8 9 0", "Q W E R T Y U I O P",
                "A S D F G H J K L", "Z X C V B N M")
        for row, line in enumerate(keys):
            for column, key in enumerate(line.split()):
                button = QPushButton(key)
                button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                button.clicked.connect(lambda _, value=key: self.type_key(value))
                grid.addWidget(button, row, column)
        for column, (key, label) in enumerate(((" ", "Espacio"), ("BACKSPACE", "⌫"), ("ENTER", "Enter"))):
            button = QPushButton(label)
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.clicked.connect(lambda _, value=key: self.type_key(value))
            grid.addWidget(button, 4, column * 3, 1, 3)
        layout.addLayout(grid)
        self.set_app_widget(panel)
        self.target: QWidget | None = None
        app = QApplication.instance()
        if app is not None:
            app.focusChanged.connect(self.remember_target)

    def remember_target(self, old: QWidget | None, new: QWidget | None) -> None:
        """Recuerda un campo externo al teclado virtual."""
        if new is not None and not self.isAncestorOf(new) and new.window() is not self:
            self.target = new

    def type_key(self, key: str) -> None:
        """Envía una tecla textual al último campo de texto enfocado."""
        target = self.target
        if target is None:
            return
        if key == "BACKSPACE" and isinstance(target, QLineEdit):
            target.backspace()
        elif key == "BACKSPACE" and hasattr(target, "textCursor"):
            cursor = target.textCursor()
            cursor.deletePreviousChar()
            target.setTextCursor(cursor)
        elif key == "ENTER":
            event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Return, Qt.KeyboardModifier.NoModifier)
            QApplication.sendEvent(target, event)
        else:
            text = " " if key == " " else key.lower()
            if isinstance(target, QLineEdit):
                target.insert(text)
            elif hasattr(target, "insertPlainText"):
                target.insertPlainText(text)
