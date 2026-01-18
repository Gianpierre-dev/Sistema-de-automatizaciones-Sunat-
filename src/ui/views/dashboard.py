from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QGridLayout, QPushButton, QSizePolicy,
    QScrollArea
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont


class StatCard(QFrame):
    """Tarjeta de estadística responsive."""
    clicked = Signal(str)

    def __init__(self, titulo: str, valor: str, color: str = "#0066cc", card_id: str = "", parent=None):
        super().__init__(parent)
        self.card_id = card_id
        self.color = color
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumWidth(150)
        self.setMinimumHeight(100)
        self.setMaximumHeight(120)
        self._setup_style()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(5)

        self.lbl_titulo = QLabel(titulo)
        self.lbl_titulo.setStyleSheet("color: #666; font-size: 11px; background: transparent;")
        self.lbl_titulo.setWordWrap(True)
        layout.addWidget(self.lbl_titulo)

        self.lbl_valor = QLabel(valor)
        self.lbl_valor.setFont(QFont("Arial", 22, QFont.Bold))
        self.lbl_valor.setStyleSheet(f"color: {color}; background: transparent;")
        layout.addWidget(self.lbl_valor)

        layout.addStretch()

    def _setup_style(self):
        self.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 10px;
                border-left: 4px solid {self.color};
            }}
            QFrame:hover {{
                background-color: #f8f9fa;
            }}
        """)

    def set_value(self, valor: str):
        self.lbl_valor.setText(valor)

    def mousePressEvent(self, event):
        if self.card_id:
            self.clicked.emit(self.card_id)
        super().mousePressEvent(event)


class FlowLayout(QVBoxLayout):
    """Layout que reorganiza widgets en filas según el ancho disponible."""
    pass


class DashboardView(QWidget):
    navigate_to = Signal(str)  # Señal para navegar a otra vista

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._setup_ui()

    def _setup_ui(self):
        # Scroll area principal
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
        """)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Header
        header = QWidget()
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(5)

        title = QLabel("Dashboard")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        header_layout.addWidget(title)

        subtitle = QLabel("Resumen de documentos tributarios")
        subtitle.setStyleSheet("color: #666; font-size: 14px;")
        header_layout.addWidget(subtitle)

        layout.addWidget(header)

        # Grid de estadísticas (responsive)
        self.stats_widget = QWidget()
        self.stats_layout = QGridLayout(self.stats_widget)
        self.stats_layout.setSpacing(15)
        self.stats_layout.setContentsMargins(0, 0, 0, 0)

        # Tarjetas
        self.cards = []
        cards_data = [
            ("Facturas Emitidas", "0", "#0066cc", "facturas_emitidas"),
            ("Facturas Recibidas", "0", "#00aa44", "facturas_recibidas"),
            ("Boletas Emitidas", "0", "#ff9900", "boletas_emitidas"),
            ("Boletas Recibidas", "0", "#9933cc", "boletas_recibidas"),
            ("Notas de Crédito", "0", "#cc0066", ""),
            ("Notas de Débito", "0", "#006666", ""),
            ("Guías Remisión", "0", "#336699", "guias_remision_emitidas"),
            ("Guías Transportista", "0", "#996633", "guias_transportista_emitidas"),
        ]

        for i, (titulo, valor, color, card_id) in enumerate(cards_data):
            card = StatCard(titulo, valor, color, card_id)
            card.clicked.connect(self._on_card_clicked)
            self.cards.append(card)
            row = i // 4
            col = i % 4
            self.stats_layout.addWidget(card, row, col)

        # Hacer columnas expandibles
        for i in range(4):
            self.stats_layout.setColumnStretch(i, 1)

        layout.addWidget(self.stats_widget)

        # Acciones rápidas
        actions_frame = QFrame()
        actions_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        actions_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
            }
        """)
        actions_layout = QVBoxLayout(actions_frame)
        actions_layout.setContentsMargins(20, 15, 20, 15)
        actions_layout.setSpacing(15)

        actions_title = QLabel("Acciones Rápidas")
        actions_title.setFont(QFont("Arial", 16, QFont.Bold))
        actions_layout.addWidget(actions_title)

        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)

        btn_sync = QPushButton("🔄 Sincronizar Todo")
        btn_sync.setMinimumHeight(45)
        btn_sync.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        btn_sync.setStyleSheet("""
            QPushButton {
                background-color: #0066cc;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0055aa; }
        """)
        buttons_layout.addWidget(btn_sync)

        btn_export = QPushButton("📊 Exportar")
        btn_export.setMinimumHeight(45)
        btn_export.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        btn_export.setStyleSheet("""
            QPushButton {
                background-color: #00aa44;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #008833; }
        """)
        buttons_layout.addWidget(btn_export)

        btn_config = QPushButton("⚙ Configuración")
        btn_config.setMinimumHeight(45)
        btn_config.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        btn_config.setStyleSheet("""
            QPushButton {
                background-color: #666;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #555; }
        """)
        btn_config.clicked.connect(lambda: self.navigate_to.emit("configuracion"))
        buttons_layout.addWidget(btn_config)

        actions_layout.addLayout(buttons_layout)
        layout.addWidget(actions_frame)

        # Actividad reciente
        activity_frame = QFrame()
        activity_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        activity_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
            }
        """)
        activity_layout = QVBoxLayout(activity_frame)
        activity_layout.setContentsMargins(20, 15, 20, 15)

        activity_title = QLabel("Actividad Reciente")
        activity_title.setFont(QFont("Arial", 16, QFont.Bold))
        activity_layout.addWidget(activity_title)

        self.activity_list = QVBoxLayout()
        self.activity_list.setSpacing(5)

        # Placeholder
        no_activity = QLabel("No hay actividad reciente.\nComienza descargando documentos desde SUNAT.")
        no_activity.setStyleSheet("color: #999; padding: 30px;")
        no_activity.setAlignment(Qt.AlignCenter)
        self.activity_list.addWidget(no_activity)

        activity_layout.addLayout(self.activity_list)
        activity_layout.addStretch()

        layout.addWidget(activity_frame, 1)

        scroll.setWidget(content)

        # Layout principal
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    def _on_card_clicked(self, card_id: str):
        if card_id:
            self.navigate_to.emit(card_id)

    def update_stats(self, stats: dict):
        """Actualiza las estadísticas del dashboard."""
        for card in self.cards:
            if card.card_id in stats:
                card.set_value(str(stats[card.card_id]))

    def add_activity(self, text: str, timestamp: str = ""):
        """Agrega una actividad al historial."""
        activity = QLabel(f"• {text}" + (f"  ({timestamp})" if timestamp else ""))
        activity.setStyleSheet("color: #333; padding: 5px 0;")
        self.activity_list.insertWidget(0, activity)

    def resizeEvent(self, event):
        """Reorganiza las tarjetas según el ancho."""
        super().resizeEvent(event)
        width = event.size().width()

        # Determinar número de columnas basado en ancho
        if width < 600:
            cols = 2
        elif width < 900:
            cols = 3
        else:
            cols = 4

        # Reorganizar tarjetas
        for i, card in enumerate(self.cards):
            self.stats_layout.removeWidget(card)
            row = i // cols
            col = i % cols
            self.stats_layout.addWidget(card, row, col)

        # Actualizar stretch
        for i in range(4):
            self.stats_layout.setColumnStretch(i, 1 if i < cols else 0)
