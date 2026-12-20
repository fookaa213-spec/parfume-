import sqlite3

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from models.product_model import ProductModel
from services.barcode_service import save_barcode_image
from views.product_dialog import ProductDialog


class ProductsPage(QWidget):
    HEADERS = ["المعرف", "اسم المنتج", "الصنف", "الباركود", "الوحدة", "سعر الشراء", "سعر البيع", "الكمية"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setLayoutDirection(Qt.RightToLeft)

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(14)

        title = QLabel("إدارة المنتجات")
        title.setObjectName("pageTitle")
        root.addWidget(title)

        toolbar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("ابحث باسم المنتج أو امسح الباركود...")
        self.search_input.textChanged.connect(self.refresh)
        toolbar.addWidget(self.search_input, 1)

        add_button = QPushButton("＋ إضافة منتج")
        add_button.setObjectName("primaryButton")
        add_button.clicked.connect(self.add_product)
        toolbar.addWidget(add_button)

        edit_button = QPushButton("تعديل")
        edit_button.clicked.connect(self.edit_product)
        toolbar.addWidget(edit_button)

        delete_button = QPushButton("تعطيل")
        delete_button.clicked.connect(self.deactivate_product)
        toolbar.addWidget(delete_button)

        barcode_button = QPushButton("عرض الباركود")
        barcode_button.clicked.connect(self.show_barcode)
        toolbar.addWidget(barcode_button)
        root.addLayout(toolbar)

        self.table = QTableWidget(0, len(self.HEADERS))
        self.table.setHorizontalHeaderLabels(self.HEADERS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.doubleClicked.connect(self.edit_product)
        root.addWidget(self.table, 1)

        self.refresh()

    def refresh(self, *_):
        rows = ProductModel.get_products(self.search_input.text() if hasattr(self, "search_input") else "")
        self.table.setRowCount(len(rows))
        for row_index, product in enumerate(rows):
            values = [
                product["product_id"], product["product_name"], product["category_name"],
                product["barcode"], product["unit"], f'{product["purchase_price"]:.2f}',
                f'{product["selling_price"]:.2f}', f'{product["current_quantity"]:g}',
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row_index, column, item)
        self.table.resizeColumnsToContents()

    def _selected_product(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "اختيار منتج", "يرجى تحديد منتج أولاً.")
            return None
        product_id = int(self.table.item(row, 0).text())
        return ProductModel.get_product(product_id)

    def add_product(self):
        dialog = ProductDialog(parent=self)
        if dialog.exec():
            try:
                product_id = ProductModel.add_product(dialog.form_data())
                product = ProductModel.get_product(product_id)
                self._create_barcode_file(product)
                self.refresh()
                QMessageBox.information(self, "تم الحفظ", "تمت إضافة المنتج بنجاح.")
            except sqlite3.IntegrityError:
                QMessageBox.warning(self, "باركود مكرر", "هذا الباركود مسجل مسبقاً لمنتج آخر.")
            except Exception as error:
                QMessageBox.critical(self, "خطأ", f"تعذر حفظ المنتج:\n{error}")

    def edit_product(self):
        product = self._selected_product()
        if product is None:
            return
        dialog = ProductDialog(product=product, parent=self)
        if dialog.exec():
            try:
                ProductModel.update_product(product["product_id"], dialog.form_data())
                updated = ProductModel.get_product(product["product_id"])
                self._create_barcode_file(updated)
                self.refresh()
                QMessageBox.information(self, "تم التحديث", "تم تحديث بيانات المنتج.")
            except sqlite3.IntegrityError:
                QMessageBox.warning(self, "باركود مكرر", "هذا الباركود مسجل مسبقاً لمنتج آخر.")
            except Exception as error:
                QMessageBox.critical(self, "خطأ", f"تعذر تحديث المنتج:\n{error}")

    def deactivate_product(self):
        product = self._selected_product()
        if product is None:
            return
        answer = QMessageBox.question(
            self, "تأكيد التعطيل",
            f'هل تريد تعطيل المنتج "{product["product_name"]}"؟',
        )
        if answer == QMessageBox.Yes:
            ProductModel.deactivate_product(product["product_id"])
            self.refresh()

    def show_barcode(self):
        product = self._selected_product()
        if product is None:
            return
        try:
            path = self._create_barcode_file(product)
            QMessageBox.information(self, "ملف الباركود", f"تم إنشاء صورة الباركود في:\n{path}")
        except Exception as error:
            QMessageBox.critical(self, "خطأ في الباركود", f"تعذر إنشاء صورة الباركود:\n{error}")

    @staticmethod
    def _create_barcode_file(product):
        return save_barcode_image(product["barcode"], product["product_name"])
