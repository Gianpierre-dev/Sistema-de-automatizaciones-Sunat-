import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont

from src.ui.main_window import MainWindow

STYLESHEET = """
/* === GLOBAL === */
QWidget {
    font-family: "Segoe UI", sans-serif;
    font-size: 13px;
    color: #111827;
}

QMainWindow {
    background-color: #FAFAFA;
}

/* === TABS === */
QTabWidget::pane {
    border: none;
    background-color: #FAFAFA;
}

QTabBar {
    background: #FFFFFF;
    border-bottom: 1px solid #E5E7EB;
}

QTabBar::tab {
    background: transparent;
    color: #6B7280;
    padding: 12px 24px;
    margin: 0;
    border: none;
    border-bottom: 2px solid transparent;
    font-weight: 500;
    font-size: 13px;
}

QTabBar::tab:hover {
    color: #111827;
    background-color: #F3F4F6;
}

QTabBar::tab:selected {
    color: #2563EB;
    border-bottom: 2px solid #2563EB;
    font-weight: 600;
}

/* === INPUTS === */
QLineEdit, QDateEdit, QComboBox {
    background-color: #FFFFFF;
    border: 1px solid #D1D5DB;
    border-radius: 6px;
    padding: 8px 12px;
    color: #111827;
    min-height: 20px;
}

QLineEdit:focus, QDateEdit:focus, QComboBox:focus {
    border-color: #2563EB;
    outline: none;
}

QLineEdit:disabled, QDateEdit:disabled, QComboBox:disabled {
    background-color: #F3F4F6;
    color: #9CA3AF;
}

QComboBox::drop-down {
    border: none;
    width: 24px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #6B7280;
    margin-right: 8px;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 1px solid #E5E7EB;
    selection-background-color: #EFF6FF;
    selection-color: #2563EB;
    outline: none;
}

QDateEdit::drop-down {
    border: none;
    width: 24px;
}

/* === BUTTONS === */
QPushButton {
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: 500;
    border: 1px solid #D1D5DB;
    background-color: #FFFFFF;
    color: #374151;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #F9FAFB;
    border-color: #9CA3AF;
}

QPushButton:pressed {
    background-color: #F3F4F6;
}

QPushButton:disabled {
    background-color: #F3F4F6;
    color: #9CA3AF;
    border-color: #E5E7EB;
}

/* === CHECKBOX & RADIO === */
QCheckBox, QRadioButton {
    spacing: 6px;
    color: #374151;
}

QCheckBox::indicator, QRadioButton::indicator {
    width: 16px;
    height: 16px;
}

/* === TABLE === */
QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 8px;
    gridline-color: #F3F4F6;
    outline: none;
}

QTableWidget::item {
    padding: 10px 12px;
    border-bottom: 1px solid #F3F4F6;
}

QTableWidget::item:selected {
    background-color: #EFF6FF;
    color: #111827;
}

QHeaderView::section {
    background-color: #F9FAFB;
    color: #6B7280;
    font-weight: 600;
    font-size: 12px;
    padding: 10px 12px;
    border: none;
    border-bottom: 1px solid #E5E7EB;
    text-transform: uppercase;
}

/* === SCROLLBAR === */
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    border: none;
}

QScrollBar::handle:vertical {
    background: #D1D5DB;
    border-radius: 4px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background: #9CA3AF;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background: transparent;
    height: 8px;
    border: none;
}

QScrollBar::handle:horizontal {
    background: #D1D5DB;
    border-radius: 4px;
}

/* === PROGRESS BAR === */
QProgressBar {
    border: none;
    border-radius: 4px;
    background-color: #E5E7EB;
    text-align: center;
    color: #374151;
    font-size: 12px;
    min-height: 8px;
    max-height: 8px;
}

QProgressBar::chunk {
    background-color: #2563EB;
    border-radius: 4px;
}

/* === DIALOG === */
QDialog {
    background-color: #FFFFFF;
}

QMessageBox {
    background-color: #FFFFFF;
}

/* === TOOLTIP === */
QToolTip {
    background-color: #1F2937;
    color: #FFFFFF;
    border: none;
    padding: 6px 10px;
    border-radius: 4px;
    font-size: 12px;
}

/* === LISTWIDGET === */
QListWidget {
    background-color: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 8px;
    outline: none;
}

QListWidget::item {
    padding: 8px 12px;
    border-bottom: 1px solid #F3F4F6;
}

QListWidget::item:selected {
    background-color: #EFF6FF;
    color: #111827;
}
"""


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(STYLESHEET)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
