import qtawesome as qta

from PySide6.QtGui import QIcon

from ui.styles.colors import Colors


ICONS = {
    "dashboard": "fa6s.house",
    "designer": "fa6s.layer-group",
    "database": "fa6s.database",
    "logic": "fa6s.diagram-project",
    "preview": "fa6s.play",
    "settings": "fa6s.gear",
    "folder": "fa6s.folder-open",
    "plus": "fa6s.plus",
    "search": "fa6s.magnifying-glass",
    "save": "fa6s.floppy-disk",
    "code": "fa6s.code",
    "sparkles": "fa6s.wand-magic-sparkles",
    "arrow": "fa6s.arrow-right",
    "clock": "fa6s.clock",
    "component": "fa6s.cube",
    "project": "fa6s.file-code",
    "menu": "fa6s.bars",
}


def get_icon(name: str, color: str = Colors.TEXT, size: int = 18) -> QIcon:
    icon_name = ICONS.get(name, "fa6s.circle-question")
    return qta.icon(icon_name, color=color)


def get_icon_pixmap(name: str, color: str = Colors.TEXT, size: int = 22):
    return get_icon(name, color, size).pixmap(size, size)