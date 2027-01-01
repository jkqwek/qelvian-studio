import json
from pathlib import Path
from datetime import datetime


class ProjectManager:
    PROJECT_EXTENSION = ".qelvian"

    @staticmethod
    def create_project(name: str, folder: str) -> Path:
        name = name.strip()

        if not name:
            raise ValueError("Enter a project name.")

        invalid = '<>:"/\\|?*'
        if any(char in name for char in invalid):
            raise ValueError("The project name contains invalid characters.")

        directory = Path(folder).expanduser()
        directory.mkdir(parents=True, exist_ok=True)

        project_path = directory / f"{name}{ProjectManager.PROJECT_EXTENSION}"

        if project_path.exists():
            raise FileExistsError("A project with this name already exists.")

        data = {
            "name": name,
            "version": 1,
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "updated_at": datetime.now().isoformat(timespec="seconds"),
            "window": {
                "title": name,
                "width": 1200,
                "height": 800
            },
            "components": [],
            "database": {
                "tables": []
            },
            "logic": {
                "events": []
            }
        }

        ProjectManager._write(project_path, data)
        return project_path

    @staticmethod
    def open_project(path: str) -> dict:
        project_path = Path(path)

        if not project_path.exists():
            raise FileNotFoundError("Project file was not found.")

        with project_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict) or "name" not in data:
            raise ValueError("Invalid Qelvian project file.")

        return data

    @staticmethod
    def save_project(path: str, data: dict):
        project_path = Path(path)

        data["updated_at"] = datetime.now().isoformat(timespec="seconds")
        ProjectManager._write(project_path, data)

    @staticmethod
    def _write(path: Path, data: dict):
        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)