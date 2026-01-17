from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QGridLayout, QPushButton
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class StatCard(QFrame):
    """Tarjeta de estadística para el dashboard."""

    def __init__(self, titulo: str, valor: str, color: str = "#0066cc", parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 10px;
                border-left: 4px solid {color};
            }}
        """)
        self.setMinimumHeight(100)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)

        lbl_titulo = QLabel(titulo)
        lbl_titulo.setStyleSheet("color: #666; font-size: 12px;")
        layout.addWidget(lbl_titulo)

        lbl_valor = QLabel(valor)
        lbl_valor.setFont(QFont("Arial", 24, QFont.Bold))
        lbl_valor.setStyleSheet(f"color: {color};")
        layout.addWidget(lbl_valor)


class DashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Título
        title = QLabel("Dashboard")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        layout.addWidget(title)

        # Subtítulo
        subtitle = QLabel("Resumen de documentos tributarios")
        subtitle.setStyleSheet("color: #666; font-size: 14px;")
        layout.addWidget(subtitle)

        # Grid de estadísticas
        stats_layout = QGridLayout()
        stats_layout.setSpacing(15)

        # Tarjetas de estadísticas
        self.card_facturas_emitidas = StatCard("Facturas Emitidas", "0", "#0066cc")
        self.card_facturas_recibidas = StatCard("Facturas Recibidas", "0", "#00aa44")
        self.card_boletas_emitidas = StatCard("Boletas Emitidas", "0", "#ff9900")
        self.card_notas_credito = StatCard("Notas de Crédito", "0", "#cc0066")

        stats_layout.addWidget(self.card_facturas_emitidas, 0, 0)
        stats_layout.addWidget(self.card_facturas_recibidas, 0, 1)
        stats_layout.addWidget(self.card_boletas_emitidas, 0, 2)
        stats_layout.addWidget(self.card_notas_credito, 0, 3)

        layout.addLayout(stats_layout)

        # Acciones rápidas
        actions_frame = QFrame()
        actions_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                padding: 20px;
            }
        """)
        actions_layout = QVBoxLayout(actions_frame)

        actions_title = QLabel("Acciones Rápidas")
        actions_title.setFont(QFont("Arial", 16, QFont.Bold))
        actions_layout.addWidget(actions_title)

        buttons_layout = QHBoxLayout()

        btn_sync = QPushButton("🔄 Sincronizar Todo")
        btn_sync.setMinimumHeight(50)
        btn_sync.setStyleSheet("""
            QPushButton {
                background-color: #0066cc;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0055aa; }
        """)
        buttons_layout.addWidget(btn_sync)

        btn_export = QPushButton("📊 Exportar Reporte")
        btn_export.setMinimumHeight(50)
        btn_export.setStyleSheet("""
            QPushButton {
                background-color: #00aa44;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #008833; }
        """)
        buttons_layout.addWidget(btn_export)

        btn_config = QPushButton("⚙ Configuración")
        btn_config.setMinimumHeight(50)
        btn_config.setStyleSheet("""
            QPushButton {
                background-color: #666;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #555; }
        """)
        buttons_layout.addWidget(btn_config)

        actions_layout.addLayout(buttons_layout)
        layout.addWidget(actions_frame)

        # Actividad reciente
        activity_frame = QFrame()
        activity_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                padding: 20px;
            }
        """)
        activity_layout = QVBoxLayout(activity_frame)

        activity_title = QLabel("Actividad Reciente")
        activity_title.setFont(QFont("Arial", 16, QFont.Bold))
        activity_layout.addWidget(activity_title)

        # Placeholder para actividad
        no_activity = QLabel("No hay actividad reciente")
        no_activity.setStyleSheet("color: #999; padding: 20px;")
        no_activity.setAlignment(Qt.AlignCenter)
        activity_layout.addWidget(no_activity)

        layout.addWidget(activity_frame, 1)

    def update_stats(self, stats: dict):
        """Actualiza las estadísticas del dashboard."""
        # TODO: Implementar actualización de estadísticas
        pass
