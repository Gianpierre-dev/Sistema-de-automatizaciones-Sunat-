from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QDateEdit, QLineEdit, QProgressBar,
    QFrame, QComboBox, QMessageBox, QSizePolicy,
    QScrollArea, QGridLayout
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont

from src.data.accounts import account_manager
from src.workers.scraper_worker import ScraperWorker


class BaseDocumentView(QWidget):
    """Vista base para todos los módulos de documentos."""

    def __init__(self, modulo: int, titulo: str, parent=None):
        super().__init__(parent)
        self.modulo = modulo
        self.titulo = titulo
        self._worker = None
        self._documents = []
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Header responsive
        header_widget = QWidget()
        header_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(10)

        title_label = QLabel(self.titulo)
        title_label.setFont(QFont("Arial", 18, QFont.Bold))
        title_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        header_layout.addWidget(title_label)

        # Botón de descarga
        self.btn_descargar = QPushButton("⬇ Descargar")
        self.btn_descargar.setMinimumHeight(40)
        self.btn_descargar.setMinimumWidth(120)
        self.btn_descargar.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.btn_descargar.setStyleSheet("""
            QPushButton {
                background-color: #0066cc;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 15px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #0055aa;
            }
            QPushButton:pressed {
                background-color: #004488;
            }
            QPushButton:disabled {
                background-color: #666;
            }
        """)
        self.btn_descargar.clicked.connect(self._on_descargar)
        header_layout.addWidget(self.btn_descargar)

        layout.addWidget(header_widget)

        # Filtros responsive
        filter_frame = QFrame()
        filter_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        filter_frame.setStyleSheet("""
            QFrame {
                background-color: #f5f5f5;
                border-radius: 8px;
                padding: 5px;
            }
        """)
        filter_layout = QGridLayout(filter_frame)
        filter_layout.setContentsMargins(10, 10, 10, 10)
        filter_layout.setSpacing(10)

        # Fila 1: Fechas
        filter_layout.addWidget(QLabel("Desde:"), 0, 0)
        self.date_desde = QDateEdit()
        self.date_desde.setDate(QDate.currentDate().addMonths(-1))
        self.date_desde.setCalendarPopup(True)
        self.date_desde.setMinimumWidth(120)
        self.date_desde.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        filter_layout.addWidget(self.date_desde, 0, 1)

        filter_layout.addWidget(QLabel("Hasta:"), 0, 2)
        self.date_hasta = QDateEdit()
        self.date_hasta.setDate(QDate.currentDate())
        self.date_hasta.setCalendarPopup(True)
        self.date_hasta.setMinimumWidth(120)
        self.date_hasta.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        filter_layout.addWidget(self.date_hasta, 0, 3)

        # Fila 2: Búsqueda
        filter_layout.addWidget(QLabel("Buscar:"), 1, 0)
        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("RUC, razón social, serie...")
        self.txt_buscar.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.txt_buscar.textChanged.connect(self._on_filtrar)
        filter_layout.addWidget(self.txt_buscar, 1, 1, 1, 2)

        btn_filtrar = QPushButton("🔍 Filtrar")
        btn_filtrar.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        btn_filtrar.clicked.connect(self._on_filtrar)
        filter_layout.addWidget(btn_filtrar, 1, 3)

        # Stretch columns
        filter_layout.setColumnStretch(1, 1)
        filter_layout.setColumnStretch(3, 1)

        layout.addWidget(filter_frame)

        # Barra de progreso
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setMinimumHeight(25)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 5px;
                background-color: #e0e0e0;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #0066cc;
                border-radius: 5px;
            }
        """)
        layout.addWidget(self.progress_bar)

        # Tabla de documentos
        self.table = QTableWidget()
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Serie-Número", "Fecha", "RUC", "Razón Social",
            "Moneda", "Total", "Estado", "Acciones"
        ])

        # Configurar tabla responsive
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.Stretch)  # Razón Social se expande
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.Fixed)
        header.resizeSection(7, 80)

        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setShowGrid(False)
        self.table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #ddd;
                border-radius: 5px;
                gridline-color: transparent;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #eee;
            }
            QTableWidget::item:selected {
                background-color: #e3f2fd;
                color: black;
            }
            QHeaderView::section {
                background-color: #f8f9fa;
                padding: 10px 8px;
                border: none;
                border-bottom: 2px solid #dee2e6;
                font-weight: bold;
                color: #495057;
            }
        """)

        layout.addWidget(self.table, 1)

        # Footer
        footer_layout = QHBoxLayout()
        self.lbl_total = QLabel("Total: 0 documentos")
        self.lbl_total.setStyleSheet("color: #666; font-size: 12px;")
        footer_layout.addWidget(self.lbl_total)
        footer_layout.addStretch()

        # Empresa activa en footer
        self.lbl_empresa = QLabel("")
        self.lbl_empresa.setStyleSheet("color: #0066cc; font-size: 12px;")
        self._update_empresa_label()
        footer_layout.addWidget(self.lbl_empresa)

        layout.addLayout(footer_layout)

    def _update_empresa_label(self):
        account = account_manager.active_account
        if account:
            self.lbl_empresa.setText(f"📋 {account.display_name}")
        else:
            self.lbl_empresa.setText("⚠ Sin empresa")

    def _on_descargar(self):
        """Inicia la descarga de documentos desde SUNAT."""
        account = account_manager.active_account
        if not account:
            QMessageBox.warning(
                self,
                "Sin empresa seleccionada",
                "Agrega y selecciona una empresa en Configuración."
            )
            return

        if self._worker is not None and self._worker.isRunning():
            QMessageBox.warning(
                self,
                "Descarga en progreso",
                "Ya hay una descarga en curso. Espera a que termine."
            )
            return

        fecha_desde = self.date_desde.date().toPython()
        fecha_hasta = self.date_hasta.date().toPython()

        reply = QMessageBox.question(
            self,
            "Confirmar descarga",
            f"¿Descargar {self.titulo.lower()} desde {fecha_desde} hasta {fecha_hasta}?\n\nEmpresa: {account.display_name}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )

        if reply == QMessageBox.Yes:
            self._start_download(fecha_desde, fecha_hasta)

    def _start_download(self, fecha_desde, fecha_hasta):
        """Crea e inicia el worker de descarga."""
        self._documents = []
        self.table.setRowCount(0)
        self._update_empresa_label()

        account = account_manager.active_account

        self._worker = ScraperWorker(
            modulo=self.modulo,
            fecha_desde=fecha_desde,
            fecha_hasta=fecha_hasta,
            ruc=account.ruc,
            usuario=account.usuario,
            password=account.password,
            parent=self
        )

        self._worker.progress.connect(self._on_progress)
        self._worker.document_found.connect(self._on_document_found)
        self._worker.finished.connect(self._on_finished)
        self._worker.error.connect(self._on_error)

        self.btn_descargar.setEnabled(False)
        self.btn_descargar.setText("⏳ Descargando...")
        self.set_progress(0, "Iniciando...")

        self._worker.start()

    def _on_progress(self, percent: int, message: str):
        self.set_progress(percent, message)

    def _on_document_found(self, doc: dict):
        self._documents.append(doc)
        row = self.table.rowCount()
        self.table.insertRow(row)

        self.table.setItem(row, 0, QTableWidgetItem(doc.get("serie_numero", "")))
        self.table.setItem(row, 1, QTableWidgetItem(doc.get("fecha", "")))
        self.table.setItem(row, 2, QTableWidgetItem(doc.get("ruc", "")))
        self.table.setItem(row, 3, QTableWidgetItem(doc.get("razon_social", "")))
        self.table.setItem(row, 4, QTableWidgetItem(doc.get("moneda", "PEN")))
        self.table.setItem(row, 5, QTableWidgetItem(doc.get("total", "")))
        self.table.setItem(row, 6, QTableWidgetItem(doc.get("estado", "")))

        btn_ver = QPushButton("👁")
        btn_ver.setStyleSheet("""
            QPushButton {
                padding: 5px 10px;
                border: none;
                background: transparent;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #e3f2fd;
                border-radius: 3px;
            }
        """)
        self.table.setCellWidget(row, 7, btn_ver)

        self.lbl_total.setText(f"Total: {len(self._documents)} documentos")

    def _on_finished(self, success: bool, message: str):
        self.btn_descargar.setEnabled(True)
        self.btn_descargar.setText("⬇ Descargar")
        self.set_progress(100, "")

        if success:
            QMessageBox.information(self, "Completado", message)
        else:
            QMessageBox.warning(self, "Falló", message)

    def _on_error(self, error_message: str):
        QMessageBox.critical(self, "Error", f"Error:\n{error_message}")

    def _on_filtrar(self):
        texto = self.txt_buscar.text().lower()
        for row in range(self.table.rowCount()):
            match = False
            for col in range(self.table.columnCount() - 1):
                item = self.table.item(row, col)
                if item and texto in item.text().lower():
                    match = True
                    break
            self.table.setRowHidden(row, not match if texto else False)

    def set_progress(self, value: int, text: str = ""):
        self.progress_bar.setVisible(value < 100)
        self.progress_bar.setValue(value)
        if text:
            self.progress_bar.setFormat(f"  {text}  ")

    def load_documents(self, documents: list):
        self.table.setRowCount(len(documents))
        for row, doc in enumerate(documents):
            self.table.setItem(row, 0, QTableWidgetItem(f"{doc.serie}-{doc.numero}"))
            self.table.setItem(row, 1, QTableWidgetItem(doc.fecha_emision.strftime("%d/%m/%Y")))
            self.table.setItem(row, 2, QTableWidgetItem(doc.ruc_tercero or ""))
            self.table.setItem(row, 3, QTableWidgetItem(doc.razon_social_tercero or ""))
            self.table.setItem(row, 4, QTableWidgetItem(doc.moneda))
            self.table.setItem(row, 5, QTableWidgetItem(f"{doc.monto_total:,.2f}"))
            self.table.setItem(row, 6, QTableWidgetItem(doc.estado.value))

            btn_ver = QPushButton("👁")
            btn_ver.setStyleSheet("padding: 5px 10px; border: none;")
            self.table.setCellWidget(row, 7, btn_ver)

        self.lbl_total.setText(f"Total: {len(documents)} documentos")

    def cancel_download(self):
        if self._worker and self._worker.isRunning():
            self._worker.cancel()
            self.btn_descargar.setEnabled(True)
            self.btn_descargar.setText("⬇ Descargar")
            self.set_progress(100, "")

    def showEvent(self, event):
        """Actualiza la empresa al mostrar la vista."""
        super().showEvent(event)
        self._update_empresa_label()
