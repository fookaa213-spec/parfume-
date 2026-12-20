import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QMessageBox

from database.connection import initialize_database
from views.main_window import MainWindow


STYLESHEET = """
QMainWindow, QWidget { background: #f5f3f0; color: #292522; font-family: 'Segoe UI', 'Arial'; font-size: 10pt; }
#sidebar { background: #25201f; }
#brandTitle { color: #f0d7ad; font-size: 25pt; font-weight: 700; letter-spacing: 2px; }
#sidebarSubtitle { color: #c6b9ad; font-size: 9pt; }
#navButton { color: #f4eee8; background: transparent; border: 0; border-radius: 8px; padding: 12px; text-align: right; }
#navButton:hover { background: #3a302d; }
#navButton:checked { background: #8a624b; color: white; font-weight: 600; }
#pageTitle { font-size: 22pt; font-weight: 700; color: #342925; }
#mutedText { color: #82766e; }
#statCard { background: white; border: 1px solid #e9e1da; border-radius: 12px; padding: 16px; min-height: 105px; }
#statValue { color: #80583f; font-size: 25pt; font-weight: 700; }
#hintBox { background: #efe5da; color: #624934; border-radius: 8px; padding: 14px; }
QLineEdit, QComboBox, QDoubleSpinBox, QPlainTextEdit { background: white; border: 1px solid #d9cec4; border-radius: 6px; padding: 7px; min-height: 22px; }
QPushButton { background: white; border: 1px solid #d9cec4; border-radius: 7px; padding: 8px 13px; }
QPushButton:hover { background: #f0e7df; }
#primaryButton { background: #80583f; color: white; border: 1px solid #80583f; font-weight: 600; }
#primaryButton:hover { background: #694631; }
QTableWidget { background: white; alternate-background-color: #faf7f4; border: 1px solid #e5ddd6; border-radius: 8px; gridline-color: #eee8e2; }
QHeaderView::section { background: #e9ded4; color: #47362d; padding: 9px; border: 0; font-weight: 700; }
"""


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("PARFUME")
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(STYLESHEET)
    app.setLayoutDirection(Qt.RightToLeft)

    try:
        initialize_database()
        window = MainWindow()
        window.show()
        return app.exec()
    except Exception as error:
        QMessageBox.critical(None, "تعذر تشغيل البرنامج", f"حدث خطأ أثناء تشغيل PARFUME:\n{error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
