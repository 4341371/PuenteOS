"""Calculadora con modos estándar y científico básico."""

from __future__ import annotations

from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (
    QGridLayout, QLabel, QLCDNumber, QListWidget, QPushButton,
    QTabWidget, QVBoxLayout, QWidget,
)

from apps.base_app import AppWindow


class CalculatorApp(AppWindow):
    """Calculadora interactiva con historial."""

    def __init__(self) -> None:
        super().__init__("Calculadora", 520, 430)
        panel = QWidget()
        main = QVBoxLayout(panel)
        self.display = QLCDNumber()
        self.display.setDigitCount(12)
        main.addWidget(self.display)

        tabs = QTabWidget()
        tabs.addTab(self.make_grid(), "Estándar")
        tabs.addTab(self.make_scientific(), "Científica")
        tabs.addTab(QLabel("Modo desarrollador: binario / hex"), "Programador")
        main.addWidget(tabs)
        self.history = QListWidget()
        self.history.setFixedWidth(140)
        main.addWidget(self.history)
        self.expression = ""
        self.set_app_widget(panel)

    def make_grid(self) -> QWidget:
        """Crea botones estándar."""
        widget = QWidget()
        grid = QGridLayout(widget)
        labels = ("7", "8", "9", "/", "4", "5", "6", "*", "1", "2", "3", "-", "0", "C", "=", "+")
        for index, label in enumerate(labels):
            button = QPushButton(label)
            button.clicked.connect(lambda _, text=label: self.press(text))
            grid.addWidget(button, index // 4, index % 4)
        return widget

    def make_scientific(self) -> QWidget:
        """Crea botones científicos básicos."""
        widget = QWidget()
        grid = QGridLayout(widget)
        for index, label in enumerate(("(", ")", "sqrt", "pow", "%", "pi", "e", "C")):
            button = QPushButton(label)
            button.clicked.connect(lambda _, text=label: self.press(text))
            grid.addWidget(button, index // 4, index % 4)
        return widget

    def press(self, text: str) -> None:
        """Procesa pulsaciones y evalúa expresiones simples."""
        if text == "C":
            self.expression = ""
        elif text == "=":
            try:
                allowed = set("0123456789+-*/(). ")
                if set(self.expression) <= allowed:
                    result = eval(self.expression, {"__builtins__": {}}, {})
                    self.history.insertItem(0, f"{self.expression} = {result}")
                    self.display.display(str(result))
                    self.expression = str(result)
                else:
                    self.display.display("TÍA")
            except (ZeroDivisionError, SyntaxError):
                self.display.display("PUM")
        else:
            self.expression += text
            self.display.display(self.expression)
