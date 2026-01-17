import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont

# Intentar aplicar tema Material
try:
    from qt_material import apply_stylesheet
    HAS_MATERIAL = True
except ImportError:
    HAS_MATERIAL = False

from src.ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)

    # Configurar fuente por defecto
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Aplicar tema Material si está disponible
    if HAS_MATERIAL:
        apply_stylesheet(app, theme='dark_blue.xml')

    # Crear y mostrar ventana principal
    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
