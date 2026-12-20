import sqlite3

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QVBoxLayout,
)

from models.product_model import ProductModel


class ProductDialog(QDialog):
    def __init__(self, product=None, parent=None):
        super().__init__(parent)
        self.product = product
        self.setWindowTitle("إضافة منتج" if product is None else "تعديل منتج")
        self.setMinimumWidth(440)
        self.setLayoutDirection(Qt.RightToLeft)

        root = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(12)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("مثال: عطر مسك أبيض")

        self.category_input = QComboBox()
        for category in ProductModel.get_categories():
            self.category_input.addItem(category["category_name"], category["category_id"])

        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("اتركه فارغاً لإنشاء باركود داخلي تلقائياً")

        self.unit_input = QComboBox()
        self.unit_input.addItems(["قطعة", "قارورة", "ملليلتر", "علبة", "مجموعة"])

        self.purchase_price_input = self._money_input()
        self.selling_price_input = self._money_input()
        self.quantity_input = self._quantity_input()
        self.minimum_input = self._quantity_input()
        self.description_input = QPlainTextEdit()
        self.description_input.setMaximumHeight(75)

        form.addRow("اسم المنتج *", self.name_input)
        form.addRow("الصنف *", self.category_input)
        form.addRow("الباركود", self.barcode_input)
        form.addRow("وحدة القياس", self.unit_input)
        form.addRow("سعر الشراء", self.purchase_price_input)
        form.addRow("سعر البيع", self.selling_price_input)
        form.addRow("الكمية الحالية", self.quantity_input)
        form.addRow("الحد الأدنى للمخزون", self.minimum_input)
        form.addRow("ملاحظات", self.description_input)
        root.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setText("حفظ")
        buttons.button(QDialogButtonBox.Cancel).setText("إلغاء")
        buttons.accepted.connect(self._validate_and_accept)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

        if product is not None:
            self._load_product()

    @staticmethod
    def _money_input():
        field = QDoubleSpinBox()
        field.setRange(0, 999999999)
        field.setDecimals(2)
        field.setSuffix(" دج")
        return field

    @staticmethod
    def _quantity_input():
        field = QDoubleSpinBox()
        field.setRange(0, 999999999)
        field.setDecimals(3)
        return field

    def _load_product(self):
        p = self.product
        self.name_input.setText(p["product_name"])
        category_index = self.category_input.findData(p["category_id"])
        if category_index >= 0:
            self.category_input.setCurrentIndex(category_index)
        self.barcode_input.setText(p["barcode"] or "")
        self.unit_input.setCurrentText(p["unit"])
        self.purchase_price_input.setValue(p["purchase_price"])
        self.selling_price_input.setValue(p["selling_price"])
        self.quantity_input.setValue(p["current_quantity"])
        self.minimum_input.setValue(p["min_quantity"])
        self.description_input.setPlainText(p["description"] or "")

    def form_data(self):
        barcode = self.barcode_input.text().strip()
        barcode_type = "INTERNAL" if not barcode else "ORIGINAL"
        if self.product is not None and barcode == (self.product["barcode"] or ""):
            barcode_type = self.product["barcode_type"]
        return {
            "product_name": self.name_input.text().strip(),
            "category_id": self.category_input.currentData(),
            "barcode": barcode or None,
            "barcode_type": barcode_type,
            "unit": self.unit_input.currentText(),
            "purchase_price": self.purchase_price_input.value(),
            "selling_price": self.selling_price_input.value(),
            "current_quantity": self.quantity_input.value(),
            "min_quantity": self.minimum_input.value(),
            "description": self.description_input.toPlainText().strip(),
        }

    def _validate_and_accept(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "بيانات ناقصة", "يرجى إدخال اسم المنتج.")
            self.name_input.setFocus()
            return
        if self.category_input.currentData() is None:
            QMessageBox.warning(self, "بيانات ناقصة", "يرجى اختيار صنف المنتج.")
            return
        self.accept()
