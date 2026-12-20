from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QVBoxLayout, QWidget

from models.product_model import ProductModel


class DashboardPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setLayoutDirection(Qt.RightToLeft)

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)

        title = QLabel("لوحة التحكم")
        title.setObjectName("pageTitle")
        subtitle = QLabel("نظرة عامة على نشاط محل PARFUME")
        subtitle.setObjectName("mutedText")
        root.addWidget(title)
        root.addWidget(subtitle)

        self.cards_layout = QGridLayout()
        self.cards_layout.setSpacing(14)
        self.product_value = self._add_card("عدد المنتجات", "0", 0, 0)
        self.quantity_value = self._add_card("إجمالي الكميات في المخزون", "0", 0, 1)
        self.low_stock_value = self._add_card("منتجات وصلت إلى الحد الأدنى", "0", 0, 2)
        root.addLayout(self.cards_layout)
        root.addStretch()

        note = QLabel("ابدأ بإضافة أصناف المحل ومنتجاته من قسم إدارة المنتجات.")
        note.setObjectName("hintBox")
        root.addWidget(note)
        self.refresh_stats()

    def _add_card(self, caption: str, value: str, row: int, column: int) -> QLabel:
        card = QFrame()
        card.setObjectName("statCard")
        layout = QVBoxLayout(card)
        label = QLabel(caption)
        label.setObjectName("mutedText")
        value_label = QLabel(value)
        value_label.setObjectName("statValue")
        layout.addWidget(label)
        layout.addWidget(value_label)
        self.cards_layout.addWidget(card, row, column)
        return value_label

    def refresh_stats(self):
        stats = ProductModel.get_dashboard_stats()
        self.product_value.setText(str(stats["product_count"]))
        self.quantity_value.setText(f'{stats["total_quantity"]:g}')
        self.low_stock_value.setText(str(stats["low_stock_count"]))
