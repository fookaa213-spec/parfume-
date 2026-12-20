from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
    QMessageBox,
)

from views.dashboard_page import DashboardPage
from views.products_page import ProductsPage


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PARFUME | إدارة محل العطور والهدايا")
        self.resize(1250, 780)
        self.setMinimumSize(1050, 650)

        central = QWidget()
        central.setLayoutDirection(Qt.RightToLeft)
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(230)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(18, 24, 18, 18)
        side_layout.setSpacing(10)

        brand = QLabel("PARFUME")
        brand.setObjectName("brandTitle")
        side_layout.addWidget(brand)
        tagline = QLabel("إدارة المحل")
        tagline.setObjectName("sidebarSubtitle")
        side_layout.addWidget(tagline)
        side_layout.addSpacing(24)

        self.pages = QStackedWidget()
        self.dashboard_page = DashboardPage()
        self.products_page = ProductsPage()
        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.products_page)

        self.nav_buttons = []
        menu_items = [
            ("لوحة التحكم", 0),
            ("إدارة المنتجات", 1),
        ]
        for text, index in menu_items:
            button = QPushButton(text)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: self.open_page(i))
            side_layout.addWidget(button)
            self.nav_buttons.append(button)

        side_layout.addStretch()
        version = QLabel("الإصدار الأولي 0.1")
        version.setObjectName("sidebarSubtitle")
        side_layout.addWidget(version)

        root.addWidget(sidebar)
        root.addWidget(self.pages, 1)
        self.open_page(0)

    def open_page(self, index: int):
        self.pages.setCurrentIndex(index)
        for button_index, button in enumerate(self.nav_buttons):
            button.setChecked(button_index == index)
        if index == 0:
            self.dashboard_page.refresh_stats()
        elif index == 1:
            self.products_page.refresh()


def show_startup_error(message: str):
    QMessageBox.critical(None, "خطأ في تشغيل PARFUME", message)
