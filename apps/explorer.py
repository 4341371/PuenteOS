"""Ventana y disposición del explorador de archivos puenteOS."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QFileSystemModel, QLabel, QLineEdit, QListView, QPlainTextEdit,
    QSplitter, QStackedWidget, QToolBar, QTreeView, QVBoxLayout,
    QWidget, QListWidget,
)

from apps.base_app import AppWindow
from apps.explorer_navigation import ExplorerNavigationMixin
from apps.explorer_operations import ExplorerOperationsMixin


class ExplorerApp(ExplorerNavigationMixin, ExplorerOperationsMixin, AppWindow):
    """Interfaz del Cajón de Dinamita con vistas, bibliotecas y preview."""

    def __init__(self) -> None:
        super().__init__("Cajón de Dinamita", 1040, 680)
        self.model = QFileSystemModel(self)
        # Arranca en la carpeta personal: indexar / completo sería un deporte extremo.
        self.model.setRootPath(str(Path.home()))
        self.model.setReadOnly(False)
        self.model.setNameFilterDisables(False)
        self.current_path = str(Path.home())
        self.back_history: list[str] = []
        self.forward_history: list[str] = []
        self.clipboard_paths: list[Path] = []
        self.clipboard_cut = False
        self.undo_entries: list[tuple[Path, Path]] = []

        toolbar = QToolBar()
        toolbar.setObjectName("explorerToolbar")
        self.back_action = QAction("◀", self)
        self.forward_action = QAction("▶", self)
        up_action = QAction("↑", self)
        refresh_action = QAction("⟳", self)
        new_folder_action = QAction("Nueva carpeta", self)
        view_action = QAction("Iconos / Detalles", self)
        self.back_action.triggered.connect(self.go_back)
        self.forward_action.triggered.connect(self.go_forward)
        up_action.triggered.connect(self.go_up)
        refresh_action.triggered.connect(self.refresh)
        new_folder_action.triggered.connect(self.new_folder)
        view_action.triggered.connect(self.toggle_view)
        for action in (self.back_action, self.forward_action, up_action, refresh_action):
            toolbar.addAction(action)
        toolbar.addSeparator()
        self.address = QLineEdit()
        self.address.setObjectName("explorerAddress")
        self.address.returnPressed.connect(self.navigate_address)
        self.address.setToolTip("Ruta completa. Los atajos no incluyen dinamita.")
        toolbar.addWidget(self.address)
        self.search = QLineEdit()
        self.search.setObjectName("explorerSearch")
        self.search.setPlaceholderText("Buscar en esta carpeta… (F3)")
        self.search.textChanged.connect(self.apply_search)
        toolbar.addWidget(self.search)
        toolbar.addAction(new_folder_action)
        toolbar.addAction(view_action)

        self.quick_access = QListWidget()
        self.quick_access.setObjectName("explorerQuickAccess")
        self.quick_access.setMaximumHeight(160)
        self.quick_access.itemClicked.connect(self.open_quick_location)
        self.quick_access.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.quick_access.customContextMenuRequested.connect(self.show_quick_context)
        self._populate_quick_access()

        self.tree = QTreeView()
        self.tree.setModel(self.model)
        self.tree.setRootIndex(self.model.index(str(Path.home())))
        self.tree.setHeaderHidden(True)
        for column in range(1, 4):
            self.tree.hideColumn(column)
        self.tree.clicked.connect(self.navigate_index)
        sidebar = QWidget()
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.addWidget(QLabel("Acceso rápido y bibliotecas"))
        sidebar_layout.addWidget(self.quick_access)
        sidebar_layout.addWidget(self.tree, 1)

        self.icons = QListView()
        self.icons.setModel(self.model)
        self.icons.setViewMode(QListView.ViewMode.IconMode)
        self.icons.setResizeMode(QListView.ResizeMode.Adjust)
        self.icons.setIconSize(QSize(56, 56))
        self.icons.setSelectionMode(QListView.SelectionMode.ExtendedSelection)
        self.icons.setDragEnabled(True)
        self.icons.setAcceptDrops(True)
        self.icons.setDropIndicatorShown(True)
        self.icons.doubleClicked.connect(self.open_item)
        self.icons.clicked.connect(self.preview_index)
        self.icons.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.icons.customContextMenuRequested.connect(self.show_context_menu)

        self.details = QTreeView()
        self.details.setModel(self.model)
        self.details.setSortingEnabled(True)
        self.details.sortByColumn(0, Qt.SortOrder.AscendingOrder)
        self.details.setSelectionMode(QTreeView.SelectionMode.ExtendedSelection)
        self.details.doubleClicked.connect(self.open_item)
        self.details.clicked.connect(self.preview_index)
        self.details.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.details.customContextMenuRequested.connect(self.show_context_menu)
        self.views = QStackedWidget()
        self.views.addWidget(self.icons)
        self.views.addWidget(self.details)

        self.preview_image = QLabel("Selecciona un archivo. No muerde.")
        self.preview_image.setObjectName("filePreviewImage")
        self.preview_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_image.setMinimumHeight(130)
        self.preview_text = QPlainTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setMaximumBlockCount(250)
        self.preview_text.setPlaceholderText("Vista previa del contenido")
        self.details_label = QLabel("El panel de detalles espera órdenes.")
        self.details_label.setWordWrap(True)
        self.preview_panel = QWidget()
        preview_layout = QVBoxLayout(self.preview_panel)
        preview_layout.addWidget(QLabel("Vista previa"))
        preview_layout.addWidget(self.preview_image)
        preview_layout.addWidget(self.preview_text, 1)
        preview_layout.addWidget(self.details_label)

        content_split = QSplitter()
        content_split.addWidget(self.views)
        content_split.addWidget(self.preview_panel)
        content_split.setSizes([650, 230])
        main_split = QSplitter()
        main_split.addWidget(sidebar)
        main_split.addWidget(content_split)
        main_split.setSizes([245, 795])
        self.status = QLabel()
        self.status.setObjectName("explorerStatus")
        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addWidget(main_split, 1)
        root_layout.addWidget(self.status)
        self.set_app_widget(root)
        self.content_layout.insertWidget(0, toolbar)
        self.navigate(self.current_path, remember=False)
        self.model.directoryLoaded.connect(lambda _: self.update_status())
