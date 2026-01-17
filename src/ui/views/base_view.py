from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QDateEdit, QLineEdit, QProgressBar,
    QFrame, QComboBox
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont


class BaseDocumentView(QWidget):
    """Vista base para todos los módulos de documentos."""

    def __init__(self, modulo: int, titulo: str, parent=None):
        super().__init__(parent)
        self.modulo = modulo
        self.titulo = titulo
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header
        header_layout = QHBoxLayout()

        title_label = QLabel(self.titulo)
        title_label.setFont(QFont("Arial", 18, QFont.Bold))
        header_layout.addWidget(title_label)

        header_layout.addStretch()

        # Botón de descarga
        self.btn_descargar = QPushButton("⬇ Descargar de SUNAT")
        self.btn_descargar.setMinimumHeight(40)
        self.btn_descargar.setStyleSheet("""
            QPushButton {
                background-color: #0066cc;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0055aa;
            }
            QPushButton:pressed {
                background-color: #004488;
            }
        """)
        self.btn_descargar.clicked.connect(self._on_descargar)
        header_layout.addWidget(self.btn_descargar)

        layout.addLayout(header_layout)

        # Filtros
        filter_frame = QFrame()
        filter_frame.setStyleSheet("""
            QFrame {
                background-color: #f5f5f5;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        filter_layout = QHBoxLayout(filter_frame)

        # Fecha desde
        filter_layout.addWidget(QLabel("Desde:"))
        self.date_desde = QDateEdit()
        self.date_desde.setDate(QDate.currentDate().addMonths(-1))
        self.date_desde.setCalendarPopup(True)
        filter_layout.addWidget(self.date_desde)

        # Fecha hasta
        filter_layout.addWidget(QLabel("Hasta:"))
        self.date_hasta = QDateEdit()
        self.date_hasta.setDate(QDate.currentDate())
        self.date_hasta.setCalendarPopup(True)
        filter_layout.addWidget(self.date_hasta)

        # Búsqueda
        filter_layout.addWidget(QLabel("Buscar:"))
        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("RUC, razón social, serie...")
        self.txt_buscar.setMinimumWidth(200)
        filter_layout.addWidget(self.txt_buscar)

        # Botón filtrar
        btn_filtrar = QPushButton("Filtrar")
        btn_filtrar.clicked.connect(self._on_filtrar)
        filter_layout.addWidget(btn_filtrar)

        filter_layout.addStretch()

        layout.addWidget(filter_frame)

        # Barra de progreso (oculta por defecto)
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setTextVisible(True)
        layout.addWidget(self.progress_bar)

        # Tabla de documentos
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Serie-Número", "Fecha", "RUC", "Razón Social",
            "Moneda", "Total", "Estado", "Acciones"
        ])

        # Configurar tabla
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.ResizeToContents)

        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #ddd;
                border-radius: 5px;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QHeaderView::section {
                background-color: #f0f0f0;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #ddd;
                font-weight: bold;
            }
        """)

        layout.addWidget(self.table, 1)

        # Footer con estadísticas
        footer_layout = QHBoxLayout()
        self.lbl_total = QLabel("Total: 0 documentos")
        footer_layout.addWidget(self.lbl_total)
        footer_layout.addStretch()
        layout.addLayout(footer_layout)

    def _on_descargar(self):
        """Sobrescribir en clases hijas para implementar descarga."""
        pass

    def _on_filtrar(self):
        """Sobrescribir en clases hijas para implementar filtrado."""
        pass

    def set_progress(self, value: int, text: str = ""):
        """Actualiza la barra de progreso."""
        self.progress_bar.setVisible(value < 100)
        self.progress_bar.setValue(value)
        if text:
            self.progress_bar.setFormat(text)

    def load_documents(self, documents: list):
        """Carga documentos en la tabla."""
        self.table.setRowCount(len(documents))

        for row, doc in enumerate(documents):
            self.table.setItem(row, 0, QTableWidgetItem(f"{doc.serie}-{doc.numero}"))
            self.table.setItem(row, 1, QTableWidgetItem(doc.fecha_emision.strftime("%d/%m/%Y")))
            self.table.setItem(row, 2, QTableWidgetItem(doc.ruc_tercero or ""))
            self.table.setItem(row, 3, QTableWidgetItem(doc.razon_social_tercero or ""))
            self.table.setItem(row, 4, QTableWidgetItem(doc.moneda))
            self.table.setItem(row, 5, QTableWidgetItem(f"{doc.monto_total:,.2f}"))
            self.table.setItem(row, 6, QTableWidgetItem(doc.estado.value))

            # Botón de acciones
            btn_ver = QPushButton("Ver")
            btn_ver.setStyleSheet("padding: 5px 10px;")
            self.table.setCellWidget(row, 7, btn_ver)

        self.lbl_total.setText(f"Total: {len(documents)} documentos")
