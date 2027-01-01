from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QStackedWidget,
    QFileDialog,
    QMessageBox,
    QFrame
)

from core.project_manager import ProjectManager
from ui.components.sidebar import Sidebar
from ui.components.top_bar import TopBar
from ui.components.dialogs import NewProjectDialog
from ui.pages.dashboard_page import DashboardPage
from ui.pages.placeholder_page import PlaceholderPage
from ui.styles.colors import Colors


PROJECT_ROOT = Path(__file__).resolve().parents[1]
IMAGES_DIR = PROJECT_ROOT / "assets" / "images"


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.current_project = None
        self.current_project_path = None

        self.setWindowTitle("Qelvian Studio")
        self.resize(1440, 900)
        self.setMinimumSize(1100, 700)

        # Иконка приложения
        logo_path = IMAGES_DIR / "logo.png"

        if logo_path.exists():
            self.setWindowIcon(QIcon(str(logo_path)))

        self.setup_ui()
        self.connect_signals()

        # Запуск в развёрнутом режиме
        self.showMaximized()

    def setup_ui(self):
        root = QWidget()
        root.setStyleSheet(
            f"background-color: {Colors.BACKGROUND};"
        )

        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.sidebar = Sidebar()

        right_area = QWidget()
        right_area.setStyleSheet(
            f"background-color: {Colors.BACKGROUND};"
        )

        right_layout = QVBoxLayout(right_area)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        self.top_bar = TopBar()

        separator = QFrame()
        separator.setFixedHeight(1)
        separator.setStyleSheet(
            f"background-color: {Colors.BORDER};"
        )

        self.pages = QStackedWidget()
        self.pages.setStyleSheet(
            f"background-color: {Colors.BACKGROUND};"
        )

        self.page_widgets = {
            "dashboard": DashboardPage(),

            "designer": PlaceholderPage(
                "Visual Designer",
                "Create beautiful desktop interfaces using "
                "a visual drag-and-drop editor.",
                "designer"
            ),

            "database": PlaceholderPage(
                "Database",
                "Create tables, manage records and connect "
                "your application to SQLite.",
                "database"
            ),

            "logic": PlaceholderPage(
                "Logic Designer",
                "Build application behavior with visual "
                "events, actions and conditions.",
                "logic"
            ),

            "preview": PlaceholderPage(
                "Preview",
                "Test your application before generating "
                "the final executable.",
                "preview"
            ),

            "settings": PlaceholderPage(
                "Settings",
                "Configure your workspace and application preferences.",
                "settings"
            )
        }

        for page in self.page_widgets.values():
            self.pages.addWidget(page)

        self.page_indices = {
            key: index
            for index, key in enumerate(self.page_widgets)
        }

        right_layout.addWidget(self.top_bar)
        right_layout.addWidget(separator)
        right_layout.addWidget(self.pages)

        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(right_area, 1)

        self.setCentralWidget(root)

        self.show_page("dashboard")

    def connect_signals(self):
        self.sidebar.page_changed.connect(self.show_page)

        self.top_bar.new_project_clicked.connect(
            self.create_project
        )
        self.top_bar.open_project_clicked.connect(
            self.open_project
        )
        self.top_bar.save_project_clicked.connect(
            self.save_project
        )

        dashboard = self.page_widgets["dashboard"]

        dashboard.new_project_clicked.connect(
            self.create_project
        )
        dashboard.open_project_clicked.connect(
            self.open_project
        )
        dashboard.page_requested.connect(
            self.show_page
        )

    def show_page(self, page):
        if page not in self.page_indices:
            return

        index = self.page_indices[page]
        self.pages.setCurrentIndex(index)

        titles = {
            "dashboard": "Dashboard",
            "designer": "UI Designer",
            "database": "Database",
            "logic": "Logic Designer",
            "preview": "Preview",
            "settings": "Settings"
        }

        self.top_bar.set_title(
            titles.get(page, "Qelvian Studio")
        )

        self.sidebar.set_active(page)

    def create_project(self):
        dialog = NewProjectDialog(self)

        if dialog.exec() != NewProjectDialog.DialogCode.Accepted:
            return

        try:
            path = ProjectManager.create_project(
                dialog.project_name,
                dialog.project_folder
            )

            self.current_project = ProjectManager.open_project(
                str(path)
            )
            self.current_project_path = str(path)

            self.update_project_title()

            QMessageBox.information(
                self,
                "Project created",
                f"Project '{dialog.project_name}' was created successfully."
            )

            self.show_page("designer")

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to create project",
                str(error)
            )

    def open_project(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Qelvian project",
            str(Path.home()),
            "Qelvian Projects (*.qelvian)"
        )

        if not path:
            return

        try:
            self.current_project = ProjectManager.open_project(path)
            self.current_project_path = path

            self.update_project_title()
            self.show_page("designer")

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to open project",
                str(error)
            )

    def save_project(self):
        if not self.current_project or not self.current_project_path:
            QMessageBox.information(
                self,
                "No project",
                "Create or open a project first."
            )
            return

        try:
            ProjectManager.save_project(
                self.current_project_path,
                self.current_project
            )

            QMessageBox.information(
                self,
                "Saved",
                "Project saved successfully."
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to save project",
                str(error)
            )

    def update_project_title(self):
        if self.current_project:
            name = self.current_project.get(
                "name",
                "Untitled"
            )

            self.setWindowTitle(
                f"{name} — Qelvian Studio"
            )