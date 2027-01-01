from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QLabel,
    QTreeWidget,
    QTreeWidgetItem,
    QWidget,
)


class HierarchyPanel(QFrame):
    item_selected = Signal(str)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("HierarchyPanel")
        self.elements = []
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 14)
        layout.setSpacing(8)

        title = QLabel("Hierarchy")
        title.setObjectName("PanelTitle")
        layout.addWidget(title)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setObjectName("HierarchyTree")
        self.tree.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.tree)

        self.root_item = QTreeWidgetItem(["Main Canvas"])
        self.tree.addTopLevelItem(self.root_item)
        self.root_item.setExpanded(True)

    def _on_item_clicked(self, item, column):
        element_id = item.data(0, Qt.ItemDataRole.UserRole)

        if element_id:
            self.item_selected.emit(element_id)

    def set_elements(self, elements):
        self.elements = list(elements)

        self.tree.clear()
        self.root_item = QTreeWidgetItem(["Main Canvas"])
        self.tree.addTopLevelItem(self.root_item)

        for element in self.elements:
            item = QTreeWidgetItem([
                f"{element.component_type.capitalize()}  ·  {element.element_name}"
            ])
            item.setData(
                0,
                Qt.ItemDataRole.UserRole,
                element.element_id,
            )
            self.root_item.addChild(item)

        self.root_item.setExpanded(True)

    def select_element(self, element):
        if element is None:
            self.tree.clearSelection()
            return

        for index in range(self.root_item.childCount()):
            item = self.root_item.child(index)

            if item.data(0, Qt.ItemDataRole.UserRole) == element.element_id:
                self.tree.setCurrentItem(item)
                return