from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QStackedWidget, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon

from src.ui.components.sidebar import Sidebar
from src.ui.views.dashboard import DashboardView
from src.ui.views.facturas import FacturasView
from src.ui.views.boletas import BoletasView
from src.ui.views.guias import GuiasRemisionView, GuiasTransportistaView
from src.ui.views.configuracion import ConfiguracionView
from src.data.database import init_db


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SUNAT Automatizador")
        self.setMinimumSize(1200, 700)

        # Inicializar base de datos
        init_db()

        # Setup UI
        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Layout principal horizontal
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = Sidebar()
        main_layout.addWidget(self.sidebar)

        # Contenedor de vistas (stacked widget)
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget, 1)

        # Crear vistas
        self.views = {
            "dashboard": DashboardView(),
            "facturas_emitidas": FacturasView(modulo=1, titulo="Facturas Emitidas"),
            "facturas_recibidas": FacturasView(modulo=2, titulo="Facturas Recibidas"),
            "boletas_emitidas": BoletasView(modulo=3, titulo="Boletas Emitidas"),
            "boletas_recibidas": BoletasView(modulo=4, titulo="Boletas Recibidas"),
            "guias_remision_emitidas": GuiasRemisionView(modulo=5, titulo="Guías de Remisión Emitidas"),
            "guias_remision_recibidas": GuiasRemisionView(modulo=6, titulo="Guías de Remisión Recibidas"),
            "guias_transportista_emitidas": GuiasTransportistaView(modulo=7, titulo="Guías Transportista Emitidas"),
            "guias_transportista_recibidas": GuiasTransportistaView(modulo=8, titulo="Guías Transportista Recibidas"),
            "configuracion": ConfiguracionView(),
        }

        # Agregar vistas al stacked widget
        for view in self.views.values():
            self.stacked_widget.addWidget(view)

    def _connect_signals(self):
        self.sidebar.menu_clicked.connect(self._on_menu_clicked)
        # Conectar actualización de cuentas
        config_view = self.views.get("configuracion")
        if config_view:
            config_view.accounts_updated.connect(self.sidebar.refresh_accounts)
        # Conectar navegación desde dashboard
        dashboard = self.views.get("dashboard")
        if dashboard:
            dashboard.navigate_to.connect(self._on_menu_clicked)

    def _on_menu_clicked(self, menu_id: str):
        if menu_id in self.views:
            view = self.views[menu_id]
            self.stacked_widget.setCurrentWidget(view)

    def closeEvent(self, event):
        reply = QMessageBox.question(
            self,
            "Confirmar salida",
            "¿Estás seguro de que deseas salir?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()
