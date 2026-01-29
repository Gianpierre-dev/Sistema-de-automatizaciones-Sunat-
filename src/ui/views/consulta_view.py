from pathlib import Path

import pandas as pd
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QCheckBox, QRadioButton, QButtonGroup, QDateEdit,
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QProgressBar, QFileDialog, QMessageBox,
    QSizePolicy, QScrollArea, QFrame, QAbstractItemView
)
from PySide6.QtCore import Qt, QDate

from src.config import settings, MODULOS
from src.data.accounts import account_manager
from src.workers.scraper_worker import ScraperWorker


class Card(QFrame):
    """Reusable card container with white background and subtle border."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            Card {
                background-color: #FFFFFF;
                border: 1px solid #E5E7EB;
                border-radius: 8px;
            }
        """)
        self.setFrameShape(QFrame.StyledPanel)


class ConsultaView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.worker = None
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # === FILTERS CARD ===
        filters_card = Card()
        filters_layout = QVBoxLayout(filters_card)
        filters_layout.setContentsMargins(20, 20, 20, 20)
        filters_layout.setSpacing(16)

        # -- Document types --
        type_header = QLabel("Tipo de documento")
        type_header.setStyleSheet("font-weight: 600; font-size: 13px; color: #374151; border: none;")
        filters_layout.addWidget(type_header)

        types_row = QHBoxLayout()
        types_row.setSpacing(20)

        self.chk_facturas = QCheckBox("Facturas")
        self.chk_boletas = QCheckBox("Boletas")
        self.chk_guias_remision = QCheckBox("Guias de Remision")
        self.chk_guias_transport = QCheckBox("Guias Transportista")

        self.chk_facturas.setChecked(True)

        self.btn_select_all = QPushButton("Todos")
        self.btn_select_all.setFixedWidth(60)
        self.btn_select_all.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                color: #2563EB;
                font-size: 12px;
                font-weight: 600;
                padding: 4px 8px;
            }
            QPushButton:hover { color: #1D4ED8; }
        """)
        self.btn_select_all.clicked.connect(self._toggle_all_types)

        for chk in [self.chk_facturas, self.chk_boletas, self.chk_guias_remision, self.chk_guias_transport]:
            types_row.addWidget(chk)
        types_row.addStretch()
        types_row.addWidget(self.btn_select_all)

        filters_layout.addLayout(types_row)

        # -- Separator --
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.HLine)
        sep1.setStyleSheet("background-color: #F3F4F6; max-height: 1px; border: none;")
        filters_layout.addWidget(sep1)

        # -- Direction --
        dir_header = QLabel("Direccion")
        dir_header.setStyleSheet("font-weight: 600; font-size: 13px; color: #374151; border: none;")
        filters_layout.addWidget(dir_header)

        dir_row = QHBoxLayout()
        dir_row.setSpacing(20)

        self.radio_emitidos = QRadioButton("Emitidos")
        self.radio_recibidos = QRadioButton("Recibidos")
        self.radio_ambos = QRadioButton("Ambos")
        self.radio_emitidos.setChecked(True)

        self.dir_group = QButtonGroup(self)
        self.dir_group.addButton(self.radio_emitidos, 0)
        self.dir_group.addButton(self.radio_recibidos, 1)
        self.dir_group.addButton(self.radio_ambos, 2)

        for radio in [self.radio_emitidos, self.radio_recibidos, self.radio_ambos]:
            dir_row.addWidget(radio)
        dir_row.addStretch()

        filters_layout.addLayout(dir_row)

        # -- Separator --
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.HLine)
        sep2.setStyleSheet("background-color: #F3F4F6; max-height: 1px; border: none;")
        filters_layout.addWidget(sep2)

        # -- Dates --
        dates_header = QLabel("Rango de fechas")
        dates_header.setStyleSheet("font-weight: 600; font-size: 13px; color: #374151; border: none;")
        filters_layout.addWidget(dates_header)

        dates_row = QHBoxLayout()
        dates_row.setSpacing(12)

        self.date_desde = QDateEdit()
        self.date_desde.setCalendarPopup(True)
        self.date_desde.setDate(QDate.currentDate().addMonths(-1))
        self.date_desde.setDisplayFormat("dd/MM/yyyy")
        self.date_desde.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        lbl_hasta = QLabel("hasta")
        lbl_hasta.setStyleSheet("color: #6B7280; border: none;")
        lbl_hasta.setAlignment(Qt.AlignCenter)

        self.date_hasta = QDateEdit()
        self.date_hasta.setCalendarPopup(True)
        self.date_hasta.setDate(QDate.currentDate())
        self.date_hasta.setDisplayFormat("dd/MM/yyyy")
        self.date_hasta.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        dates_row.addWidget(self.date_desde)
        dates_row.addWidget(lbl_hasta)
        dates_row.addWidget(self.date_hasta)

        # Quick date shortcuts
        dates_row.addSpacing(12)

        for label, months_back, set_start in [
            ("Este mes", 0, True),
            ("Mes pasado", 1, True),
            ("Este ano", 0, False),
        ]:
            btn = QPushButton(label)
            btn.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    border: 1px solid #E5E7EB;
                    color: #6B7280;
                    font-size: 11px;
                    padding: 4px 10px;
                    border-radius: 4px;
                }
                QPushButton:hover {
                    background-color: #F9FAFB;
                    color: #374151;
                    border-color: #D1D5DB;
                }
            """)
            btn.clicked.connect(lambda checked, m=months_back, s=set_start: self._set_date_shortcut(m, s))
            dates_row.addWidget(btn)

        filters_layout.addLayout(dates_row)

        # -- Separator --
        sep3 = QFrame()
        sep3.setFrameShape(QFrame.HLine)
        sep3.setStyleSheet("background-color: #F3F4F6; max-height: 1px; border: none;")
        filters_layout.addWidget(sep3)

        # -- Output folder --
        folder_header = QLabel("Carpeta de destino")
        folder_header.setStyleSheet("font-weight: 600; font-size: 13px; color: #374151; border: none;")
        filters_layout.addWidget(folder_header)

        folder_row = QHBoxLayout()
        folder_row.setSpacing(8)

        self.lbl_folder = QLabel(str(settings.data_dir))
        self.lbl_folder.setStyleSheet("""
            background-color: #F9FAFB;
            border: 1px solid #E5E7EB;
            border-radius: 6px;
            padding: 8px 12px;
            color: #374151;
            font-size: 12px;
        """)
        self.lbl_folder.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        btn_folder = QPushButton("Cambiar")
        btn_folder.clicked.connect(self._browse_folder)

        folder_row.addWidget(self.lbl_folder)
        folder_row.addWidget(btn_folder)

        filters_layout.addLayout(folder_row)

        layout.addWidget(filters_card)

        # === ACTION BUTTON ===
        self.btn_download = QPushButton("Consultar y Descargar")
        self.btn_download.setMinimumHeight(44)
        self.btn_download.setCursor(Qt.PointingHandCursor)
        self.btn_download.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: #FFFFFF;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
                padding: 12px 24px;
            }
            QPushButton:hover {
                background-color: #1D4ED8;
            }
            QPushButton:pressed {
                background-color: #1E40AF;
            }
            QPushButton:disabled {
                background-color: #93C5FD;
            }
        """)
        self.btn_download.clicked.connect(self._on_download)
        layout.addWidget(self.btn_download)

        # === PROGRESS SECTION ===
        self.progress_card = Card()
        progress_layout = QVBoxLayout(self.progress_card)
        progress_layout.setContentsMargins(20, 16, 20, 16)
        progress_layout.setSpacing(8)

        progress_top = QHBoxLayout()
        self.lbl_progress = QLabel("Descargando...")
        self.lbl_progress.setStyleSheet("font-weight: 500; color: #374151; border: none;")
        progress_top.addWidget(self.lbl_progress)

        progress_top.addStretch()

        self.btn_cancel = QPushButton("Cancelar")
        self.btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #DC2626;
                border: 1px solid #FCA5A5;
                font-size: 12px;
                padding: 4px 12px;
            }
            QPushButton:hover {
                background-color: #FEF2F2;
                border-color: #DC2626;
            }
        """)
        self.btn_cancel.clicked.connect(self._on_cancel)
        progress_top.addWidget(self.btn_cancel)

        progress_layout.addLayout(progress_top)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        progress_layout.addWidget(self.progress_bar)

        self.progress_card.setVisible(False)
        layout.addWidget(self.progress_card)

        # === RESULTS TABLE ===
        self.results_card = Card()
        results_layout = QVBoxLayout(self.results_card)
        results_layout.setContentsMargins(0, 0, 0, 0)
        results_layout.setSpacing(0)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Tipo", "Serie-Numero", "Fecha", "RUC",
            "Razon Social", "Moneda", "Total", "Estado"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(7, QHeaderView.ResizeToContents)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setSortingEnabled(True)
        self.table.setStyleSheet("QTableWidget { border: none; border-radius: 0; }")

        results_layout.addWidget(self.table)

        # Footer
        footer = QWidget()
        footer.setStyleSheet("background-color: #F9FAFB; border-top: 1px solid #E5E7EB;")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(16, 10, 16, 10)

        self.lbl_count = QLabel("0 documentos")
        self.lbl_count.setStyleSheet("color: #6B7280; font-size: 12px; border: none;")
        footer_layout.addWidget(self.lbl_count)

        footer_layout.addStretch()

        self.btn_export = QPushButton("Exportar Excel")
        self.btn_export.setStyleSheet("""
            QPushButton {
                background-color: #059669;
                color: #FFFFFF;
                border: none;
                font-size: 12px;
                font-weight: 600;
                padding: 6px 14px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #047857; }
            QPushButton:disabled { background-color: #A7F3D0; }
        """)
        self.btn_export.setEnabled(False)
        self.btn_export.clicked.connect(self._on_export)
        footer_layout.addWidget(self.btn_export)

        results_layout.addWidget(footer)

        self.results_card.setVisible(False)
        layout.addWidget(self.results_card)

        layout.addStretch()

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

    # === ACTIONS ===

    def _toggle_all_types(self):
        all_checked = all([
            self.chk_facturas.isChecked(),
            self.chk_boletas.isChecked(),
            self.chk_guias_remision.isChecked(),
            self.chk_guias_transport.isChecked(),
        ])
        new_state = not all_checked
        for chk in [self.chk_facturas, self.chk_boletas, self.chk_guias_remision, self.chk_guias_transport]:
            chk.setChecked(new_state)

    def _set_date_shortcut(self, months_back: int, set_first_day: bool):
        today = QDate.currentDate()
        if months_back > 0:
            target = today.addMonths(-months_back)
            self.date_desde.setDate(QDate(target.year(), target.month(), 1))
            last_day = QDate(target.year(), target.month(), target.daysInMonth())
            self.date_hasta.setDate(last_day)
        elif set_first_day:
            self.date_desde.setDate(QDate(today.year(), today.month(), 1))
            self.date_hasta.setDate(today)
        else:
            self.date_desde.setDate(QDate(today.year(), 1, 1))
            self.date_hasta.setDate(today)

    def _browse_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self, "Seleccionar carpeta de destino", self.lbl_folder.text()
        )
        if folder:
            self.lbl_folder.setText(folder)

    def _get_selected_modulos(self) -> list[int]:
        modulos = []
        direction = self.dir_group.checkedId()  # 0=emitidos, 1=recibidos, 2=ambos

        type_map = {
            self.chk_facturas: ("factura",),
            self.chk_boletas: ("boleta",),
            self.chk_guias_remision: ("guia_remision",),
            self.chk_guias_transport: ("guia_transportista",),
        }

        for chk, tipos in type_map.items():
            if not chk.isChecked():
                continue
            for mod_id, mod_info in MODULOS.items():
                if mod_info["tipo"] not in tipos:
                    continue
                if direction == 0 and mod_info["direccion"] != "emitida":
                    continue
                if direction == 1 and mod_info["direccion"] != "recibida":
                    continue
                modulos.append(mod_id)

        return modulos

    def _on_download(self):
        account = account_manager.active_account
        if not account:
            QMessageBox.warning(self, "Sin cuenta", "Agrega una cuenta en la pestana Cuentas primero.")
            return

        modulos = self._get_selected_modulos()
        if not modulos:
            QMessageBox.warning(self, "Sin seleccion", "Selecciona al menos un tipo de documento.")
            return

        fecha_desde = self.date_desde.date().toPython()
        fecha_hasta = self.date_hasta.date().toPython()

        if fecha_desde > fecha_hasta:
            QMessageBox.warning(self, "Fechas invalidas", "La fecha inicial no puede ser mayor que la final.")
            return

        # Prepare UI
        self.btn_download.setEnabled(False)
        self.progress_card.setVisible(True)
        self.results_card.setVisible(True)
        self.table.setRowCount(0)
        self.lbl_count.setText("0 documentos")
        self.btn_export.setEnabled(False)
        self.progress_bar.setValue(0)
        self._doc_count = 0

        # Queue all selected modules
        self._pending_modulos = list(modulos)
        self._total_modulos = len(modulos)
        self._completed_modulos = 0
        self._account = account
        self._fecha_desde = fecha_desde
        self._fecha_hasta = fecha_hasta

        self._run_next_modulo()

    def _run_next_modulo(self):
        if not self._pending_modulos:
            self._all_finished()
            return

        modulo_id = self._pending_modulos.pop(0)
        self._completed_modulos += 1
        mod_name = MODULOS.get(modulo_id, {}).get("nombre", f"Modulo {modulo_id}")
        self.lbl_progress.setText(f"[{self._completed_modulos}/{self._total_modulos}] {mod_name}...")

        self.worker = ScraperWorker(
            modulo=modulo_id,
            fecha_desde=self._fecha_desde,
            fecha_hasta=self._fecha_hasta,
            ruc=self._account.ruc,
            usuario=self._account.usuario,
            password=self._account.password,
        )
        self.worker.progress.connect(self._on_progress)
        self.worker.document_found.connect(self._on_document_found)
        self.worker.finished.connect(self._on_modulo_finished)
        self.worker.error.connect(self._on_error)
        self.worker.start()

    def _on_progress(self, percent: int, message: str):
        # Scale progress across all modules
        base = int(((self._completed_modulos - 1) / self._total_modulos) * 100)
        segment = int((1 / self._total_modulos) * percent)
        self.progress_bar.setValue(base + segment)
        self.lbl_progress.setText(
            f"[{self._completed_modulos}/{self._total_modulos}] {message}"
        )

    def _on_document_found(self, doc: dict):
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(doc.get("tipo", "")))
        self.table.setItem(row, 1, QTableWidgetItem(doc.get("serie_numero", "")))
        self.table.setItem(row, 2, QTableWidgetItem(doc.get("fecha", "")))
        self.table.setItem(row, 3, QTableWidgetItem(doc.get("ruc", "")))
        self.table.setItem(row, 4, QTableWidgetItem(doc.get("razon_social", "")))
        self.table.setItem(row, 5, QTableWidgetItem(doc.get("moneda", "")))
        self.table.setItem(row, 6, QTableWidgetItem(doc.get("total", "")))
        self.table.setItem(row, 7, QTableWidgetItem(doc.get("estado", "")))
        self._doc_count = row + 1
        self.lbl_count.setText(f"{self._doc_count} documentos")

    def _on_modulo_finished(self, success: bool, message: str):
        self.worker = None
        if not success:
            self._on_error(message)
        # Continue with next module
        self._run_next_modulo()

    def _all_finished(self):
        self.progress_card.setVisible(False)
        self.btn_download.setEnabled(True)
        self.btn_export.setEnabled(self._doc_count > 0)
        self.progress_bar.setValue(100)
        QMessageBox.information(
            self, "Listo",
            f"Descarga completada: {self._doc_count} documentos en {self._total_modulos} modulos."
        )

    def _on_error(self, message: str):
        QMessageBox.critical(self, "Error", message)

    def _on_cancel(self):
        self._pending_modulos = []
        if self.worker:
            self.worker.cancel()
        self.progress_card.setVisible(False)
        self.btn_download.setEnabled(True)
        self.worker = None

    def _on_export(self):
        if self.table.rowCount() == 0:
            return

        path, _ = QFileDialog.getSaveFileName(
            self, "Exportar a Excel",
            str(Path(self.lbl_folder.text()) / "documentos_sunat.xlsx"),
            "Excel (*.xlsx)"
        )
        if not path:
            return

        headers = []
        for col in range(self.table.columnCount()):
            headers.append(self.table.horizontalHeaderItem(col).text())

        rows = []
        for row in range(self.table.rowCount()):
            row_data = []
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                row_data.append(item.text() if item else "")
            rows.append(row_data)

        df = pd.DataFrame(rows, columns=headers)
        df.to_excel(path, index=False, engine="openpyxl")
        QMessageBox.information(self, "Exportado", f"Archivo guardado en:\n{path}")
