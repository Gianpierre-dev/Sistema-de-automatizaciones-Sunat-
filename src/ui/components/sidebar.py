from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QLabel,
    QFrame, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont


class SidebarButton(QPushButton):
    def __init__(self, text: str, menu_id: str, parent=None):
        super().__init__(text, parent)
        self.menu_id = menu_id
        self.setCheckable(True)
        self.setMinimumHeight(40)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                text-align: left;
                padding: 10px 15px;
                border: none;
                border-radius: 5px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.1);
            }
            QPushButton:checked {
                background-color: rgba(255, 255, 255, 0.2);
                font-weight: bold;
            }
        """)


class SidebarSection(QLabel):
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.6);
                font-size: 11px;
                font-weight: bold;
                padding: 15px 15px 5px 15px;
                text-transform: uppercase;
            }
        """)


class Sidebar(QWidget):
    menu_clicked = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(250)
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a2e;
                color: white;
            }
        """)

        self.buttons = []
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(2)

        # Logo/Título
        title = QLabel("SUNAT\nAutomatizador")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("padding: 20px; color: #00d9ff;")
        layout.addWidget(title)

        # Separador
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet("background-color: rgba(255,255,255,0.1);")
        layout.addWidget(separator)

        # Dashboard
        self._add_button(layout, "Dashboard", "dashboard")

        # Sección Facturas
        layout.addWidget(SidebarSection("Facturas"))
        self._add_button(layout, "Emitidas", "facturas_emitidas")
        self._add_button(layout, "Recibidas", "facturas_recibidas")

        # Sección Boletas
        layout.addWidget(SidebarSection("Boletas"))
        self._add_button(layout, "Emitidas", "boletas_emitidas")
        self._add_button(layout, "Recibidas", "boletas_recibidas")

        # Sección Guías de Remisión
        layout.addWidget(SidebarSection("Guías de Remisión"))
        self._add_button(layout, "Emitidas", "guias_remision_emitidas")
        self._add_button(layout, "Recibidas", "guias_remision_recibidas")

        # Sección Guías Transportista
        layout.addWidget(SidebarSection("Guías Transportista"))
        self._add_button(layout, "Emitidas", "guias_transportista_emitidas")
        self._add_button(layout, "Recibidas", "guias_transportista_recibidas")

        # Spacer
        layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # Separador
        separator2 = QFrame()
        separator2.setFrameShape(QFrame.HLine)
        separator2.setStyleSheet("background-color: rgba(255,255,255,0.1);")
        layout.addWidget(separator2)

        # Configuración
        self._add_button(layout, "⚙ Configuración", "configuracion")

        # Seleccionar dashboard por defecto
        if self.buttons:
            self.buttons[0].setChecked(True)

    def _add_button(self, layout: QVBoxLayout, text: str, menu_id: str):
        button = SidebarButton(text, menu_id)
        button.clicked.connect(lambda: self._on_button_clicked(button))
        layout.addWidget(button)
        self.buttons.append(button)

    def _on_button_clicked(self, clicked_button: SidebarButton):
        # Desmarcar todos los botones
        for button in self.buttons:
            button.setChecked(False)

        # Marcar el botón clickeado
        clicked_button.setChecked(True)

        # Emitir señal
        self.menu_clicked.emit(clicked_button.menu_id)
