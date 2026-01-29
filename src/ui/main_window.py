from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QTabWidget, QMessageBox, QSizePolicy
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from src.data.accounts import account_manager
from src.data.database import init_db
from src.ui.views.consulta_view import ConsultaView
from src.ui.views.cuentas_view import CuentasView
from src.ui.views.ajustes_view import AjustesView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SUNAT Automatizador")
        self.setMinimumSize(800, 600)
        self.resize(1100, 700)

        init_db()
        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # === HEADER ===
        header = QWidget()
        header.setFixedHeight(56)
        header.setStyleSheet("background-color: #FFFFFF; border-bottom: 1px solid #E5E7EB;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 0, 20, 0)
        header_layout.setSpacing(16)

        # App name
        app_name = QLabel("SUNAT Automatizador")
        app_name.setFont(QFont("Segoe UI", 15, QFont.Bold))
        app_name.setStyleSheet("color: #111827; border: none;")
        header_layout.addWidget(app_name)

        header_layout.addStretch()

        # Account selector
        acc_label = QLabel("Cuenta:")
        acc_label.setStyleSheet("color: #6B7280; font-size: 12px; border: none;")
        header_layout.addWidget(acc_label)

        self.combo_accounts = QComboBox()
        self.combo_accounts.setMinimumWidth(220)
        self.combo_accounts.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        header_layout.addWidget(self.combo_accounts)

        layout.addWidget(header)

        # === TABS ===
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)

        self.consulta_view = ConsultaView()
        self.cuentas_view = CuentasView()
        self.ajustes_view = AjustesView()

        self.tabs.addTab(self.consulta_view, "Consulta")
        self.tabs.addTab(self.cuentas_view, "Cuentas")
        self.tabs.addTab(self.ajustes_view, "Ajustes")

        layout.addWidget(self.tabs)

        self._refresh_accounts()

    def _connect_signals(self):
        self.combo_accounts.currentIndexChanged.connect(self._on_account_changed)
        self.cuentas_view.accounts_updated.connect(self._refresh_accounts)

    def _on_account_changed(self, index: int):
        if index >= 0:
            account_manager.set_active(index)

    def _refresh_accounts(self):
        self.combo_accounts.blockSignals(True)
        self.combo_accounts.clear()
        accounts = account_manager.accounts
        if accounts:
            for acc in accounts:
                self.combo_accounts.addItem(acc.display_name)
            self.combo_accounts.setCurrentIndex(account_manager.active_index)
        else:
            self.combo_accounts.addItem("Sin cuentas - ve a Cuentas")
        self.combo_accounts.blockSignals(False)

    def closeEvent(self, event):
        reply = QMessageBox.question(
            self,
            "Confirmar salida",
            "Cerrar la aplicacion?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()
