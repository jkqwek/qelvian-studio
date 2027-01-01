from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFileDialog,
    QMessageBox
)

from ui.styles.colors import Colors


class NewProjectDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.project_name = ""
        self.project_folder = str(Path.home() / "QelvianProjects")

        self.setWindowTitle("New project")
        self.setFixedWidth(480)
        self.setModal(True)

        self.setStyleSheet(f"""
            QDialog {{
                background: {Colors.SURFACE};
                border: 1px solid {Colors.BORDER};
                border-radius: 16px;
            }}

            QLabel {{
                color: {Colors.TEXT};
            }}

            QLineEdit {{
                background: {Colors.BACKGROUND};
                border: 1px solid {Colors.BORDER};
                border-radius: 9px;
                padding: 12px;
                color: {Colors.TEXT};
            }}

            QLineEdit:focus {{
                border: 1px solid {Colors.ACCENT};
            }}

            QPushButton {{
                border-radius: 9px;
                padding: 10px 16px;
                background: {Colors.SURFACE_HOVER};
            }}

            QPushButton#CreateButton {{
                background: {Colors.ACCENT};
                color: white;
                font-weight: 600;
            }}

            QPushButton#CreateButton:hover {{
                background: {Colors.ACCENT_HOVER};
            }}
        """)

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 25, 26, 24)
        layout.setSpacing(15)

        title = QLabel("Create a new project")
        title.setStyleSheet("font-size: 21px; font-weight: 700;")

        subtitle = QLabel(
            "Start building your next application with Qelvian Studio."
        )
        subtitle.setStyleSheet(
            f"color: {Colors.TEXT_SECONDARY}; font-size: 12px;"
        )
        subtitle.setWordWrap(True)

        name_label = QLabel("Project name")

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("My awesome application")

        folder_label = QLabel("Project location")

        folder_row = QHBoxLayout()
        folder_row.setSpacing(8)

        self.folder_input = QLineEdit(self.project_folder)

        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(self.browse_folder)

        folder_row.addWidget(self.folder_input, 1)
        folder_row.addWidget(browse_button)

        buttons = QHBoxLayout()
        buttons.addStretch()

        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)

        create_button = QPushButton("Create project")
        create_button.setObjectName("CreateButton")
        create_button.clicked.connect(self.create)

        buttons.addWidget(cancel_button)
        buttons.addWidget(create_button)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(8)
        layout.addWidget(name_label)
        layout.addWidget(self.name_input)
        layout.addWidget(folder_label)
        layout.addLayout(folder_row)
        layout.addSpacing(10)
        layout.addLayout(buttons)

        self.name_input.setFocus()

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Choose project folder",
            self.folder_input.text()
        )

        if folder:
            self.folder_input.setText(folder)

    def create(self):
        name = self.name_input.text().strip()
        folder = self.folder_input.text().strip()

        if not name:
            QMessageBox.warning(
                self,
                "Project name",
                "Please enter a project name."
            )
            return

        if not folder:
            QMessageBox.warning(
                self,
                "Project location",
                "Please choose a project location."
            )
            return

        self.project_name = name
        self.project_folder = folder

        self.accept()