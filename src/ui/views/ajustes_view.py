from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFileDialog, QFrame, QScrollArea
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from src.config import settings


class AjustesView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        content = QWidget()
        content.setMaximumWidth(640)

        wrapper = QHBoxLayout()
        wrapper.addStretch()
        wrapper.addWidget(content)
        wrapper.addStretch()

        container = QWidget()
        container.setLayout(wrapper)

        layout = QVBoxLayout(content)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Title
        title = QLabel("Ajustes")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet("color: #111827;")
        layout.addWidget(title)

        subtitle = QLabel("Configuracion general de la aplicacion")
        subtitle.setStyleSheet("color: #6B7280; font-size: 13px;")
        layout.addWidget(subtitle)
        layout.addSpacing(8)

        # === STORAGE CARD ===
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #E5E7EB;
                border-radius: 8px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(12)

        storage_title = QLabel("Almacenamiento")
        storage_title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        storage_title.setStyleSheet("color: #111827; border: none;")
        card_layout.addWidget(storage_title)

        storage_desc = QLabel("Carpeta donde se guardan los documentos descargados")
        storage_desc.setStyleSheet("color: #6B7280; font-size: 12px; border: none;")
        card_layout.addWidget(storage_desc)

        folder_row = QHBoxLayout()
        folder_row.setSpacing(8)

        self.lbl_folder = QLabel(str(settings.data_dir))
        self.lbl_folder.setStyleSheet("""
            background-color: #F9FAFB;
            border: 1px solid #E5E7EB;
            border-radius: 6px;
            padding: 10px 14px;
            color: #374151;
            font-size: 12px;
        """)

        btn_browse = QPushButton("Cambiar carpeta")
        btn_browse.clicked.connect(self._browse_folder)
        folder_row.addWidget(self.lbl_folder, 1)
        folder_row.addWidget(btn_browse)

        card_layout.addLayout(folder_row)

        layout.addWidget(card)

        # === APP INFO CARD ===
        info_card = QFrame()
        info_card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #E5E7EB;
                border-radius: 8px;
            }
        """)
        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(20, 20, 20, 20)
        info_layout.setSpacing(8)

        info_title = QLabel("Acerca de")
        info_title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        info_title.setStyleSheet("color: #111827; border: none;")
        info_layout.addWidget(info_title)

        version_label = QLabel("SUNAT Automatizador v1.0.0")
        version_label.setStyleSheet("color: #6B7280; font-size: 12px; border: none;")
        info_layout.addWidget(version_label)

        desc_label = QLabel("Herramienta para consultar y descargar documentos\ntributarios electronicos desde SUNAT.")
        desc_label.setStyleSheet("color: #9CA3AF; font-size: 12px; border: none;")
        info_layout.addWidget(desc_label)

        layout.addWidget(info_card)

        layout.addStretch()

        scroll.setWidget(container)
        outer.addWidget(scroll)

    def _browse_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self, "Seleccionar carpeta", self.lbl_folder.text()
        )
        if folder:
            self.lbl_folder.setText(folder)
