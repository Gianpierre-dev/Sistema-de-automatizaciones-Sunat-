from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFrame, QSpacerItem, QSizePolicy, QComboBox, QScrollArea
)
from PySide6.QtCore import Signal, Qt, QPropertyAnimation, QEasingCurve, Property
from PySide6.QtGui import QFont

from src.data.accounts import account_manager


class SidebarButton(QPushButton):
    def __init__(self, text: str, icon: str, menu_id: str, parent=None):
        super().__init__(parent)
        self.menu_id = menu_id
        self.full_text = text
        self.icon = icon
        self._collapsed = False
        self.setText(f"{icon}  {text}")
        self.setCheckable(True)
        self.setMinimumHeight(40)
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._update_style()

    def _update_style(self):
        self.setStyleSheet(f"""
            QPushButton {{
                text-align: left;
                padding: 10px 15px;
                border: none;
                border-radius: 5px;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: rgba(255, 255, 255, 0.1);
            }}
            QPushButton:checked {{
                background-color: rgba(255, 255, 255, 0.2);
                font-weight: bold;
            }}
        """)

    def set_collapsed(self, collapsed: bool):
        self._collapsed = collapsed
        if collapsed:
            self.setText(self.icon)
            self.setToolTip(self.full_text)
        else:
            self.setText(f"{self.icon}  {self.full_text}")
            self.setToolTip("")


class SidebarSection(QLabel):
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.full_text = text
        self._collapsed = False
        self.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.6);
                font-size: 11px;
                font-weight: bold;
                padding: 15px 15px 5px 15px;
                text-transform: uppercase;
            }
        """)

    def set_collapsed(self, collapsed: bool):
        self._collapsed = collapsed
        if collapsed:
            self.setText("─")
            self.setAlignment(Qt.AlignCenter)
        else:
            self.setText(self.full_text)
            self.setAlignment(Qt.AlignLeft)


class Sidebar(QWidget):
    menu_clicked = Signal(str)
    account_changed = Signal(int)
    collapsed_changed = Signal(bool)

    EXPANDED_WIDTH = 250
    COLLAPSED_WIDTH = 60

    def __init__(self, parent=None):
        super().__init__(parent)
        self._collapsed = False
        self._width = self.EXPANDED_WIDTH
        self.setMinimumWidth(self.COLLAPSED_WIDTH)
        self.setMaximumWidth(self.EXPANDED_WIDTH)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a2e;
                color: white;
            }
        """)

        self.buttons = []
        self.sections = []
        self._setup_ui()

    def _get_width(self):
        return self._width

    def _set_width(self, w):
        self._width = w
        self.setFixedWidth(int(w))

    animWidth = Property(float, _get_width, _set_width)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(2)

        # Header con toggle
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(5, 5, 5, 5)

        # Logo/Título
        self.title = QLabel("SUNAT\nAutomatizador")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setFont(QFont("Arial", 14, QFont.Bold))
        self.title.setStyleSheet("padding: 10px; color: #00d9ff;")
        self.title.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        header_layout.addWidget(self.title)

        # Botón toggle
        self.btn_toggle = QPushButton("◀")
        self.btn_toggle.setFixedSize(30, 30)
        self.btn_toggle.setCursor(Qt.PointingHandCursor)
        self.btn_toggle.setStyleSheet("""
            QPushButton {
                background-color: rgba(255,255,255,0.1);
                border: none;
                border-radius: 5px;
                color: white;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: rgba(255,255,255,0.2);
            }
        """)
        self.btn_toggle.clicked.connect(self.toggle_collapse)
        header_layout.addWidget(self.btn_toggle)

        layout.addLayout(header_layout)

        # Selector de empresa
        self.empresa_label = QLabel("Empresa activa:")
        self.empresa_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.7);
                font-size: 11px;
                padding: 5px 5px 2px 5px;
            }
        """)
        layout.addWidget(self.empresa_label)

        self.combo_empresas = QComboBox()
        self.combo_empresas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.combo_empresas.setStyleSheet("""
            QComboBox {
                background-color: #16213e;
                color: white;
                border: 1px solid #0f3460;
                border-radius: 5px;
                padding: 8px 10px;
                font-size: 12px;
                min-height: 20px;
            }
            QComboBox:hover {
                border-color: #00d9ff;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid white;
                margin-right: 5px;
            }
            QComboBox QAbstractItemView {
                background-color: #16213e;
                color: white;
                selection-background-color: #0f3460;
                border: 1px solid #0f3460;
            }
        """)
        self.combo_empresas.currentIndexChanged.connect(self._on_account_changed)
        layout.addWidget(self.combo_empresas)
        self._refresh_accounts()

        # Separador
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet("background-color: rgba(255,255,255,0.1); margin: 10px 0;")
        layout.addWidget(separator)

        # Scroll area para los botones
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: rgba(255,255,255,0.1);
                width: 6px;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255,255,255,0.3);
                border-radius: 3px;
            }
        """)

        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 0, 0)
        scroll_layout.setSpacing(2)

        # Dashboard
        self._add_button(scroll_layout, "Dashboard", "📊", "dashboard")

        # Sección Facturas
        self._add_section(scroll_layout, "Facturas")
        self._add_button(scroll_layout, "Emitidas", "📤", "facturas_emitidas")
        self._add_button(scroll_layout, "Recibidas", "📥", "facturas_recibidas")

        # Sección Boletas
        self._add_section(scroll_layout, "Boletas")
        self._add_button(scroll_layout, "Emitidas", "📤", "boletas_emitidas")
        self._add_button(scroll_layout, "Recibidas", "📥", "boletas_recibidas")

        # Sección Guías de Remisión
        self._add_section(scroll_layout, "Guías Remisión")
        self._add_button(scroll_layout, "Emitidas", "📤", "guias_remision_emitidas")
        self._add_button(scroll_layout, "Recibidas", "📥", "guias_remision_recibidas")

        # Sección Guías Transportista
        self._add_section(scroll_layout, "Guías Transp.")
        self._add_button(scroll_layout, "Emitidas", "📤", "guias_transportista_emitidas")
        self._add_button(scroll_layout, "Recibidas", "📥", "guias_transportista_recibidas")

        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll, 1)

        # Separador inferior
        separator2 = QFrame()
        separator2.setFrameShape(QFrame.HLine)
        separator2.setStyleSheet("background-color: rgba(255,255,255,0.1);")
        layout.addWidget(separator2)

        # Configuración
        self._add_button(layout, "Configuración", "⚙", "configuracion")

        # Seleccionar dashboard por defecto
        if self.buttons:
            self.buttons[0].setChecked(True)

    def _add_section(self, layout: QVBoxLayout, text: str):
        section = SidebarSection(text)
        layout.addWidget(section)
        self.sections.append(section)

    def _add_button(self, layout: QVBoxLayout, text: str, icon: str, menu_id: str):
        button = SidebarButton(text, icon, menu_id)
        button.clicked.connect(lambda: self._on_button_clicked(button))
        layout.addWidget(button)
        self.buttons.append(button)

    def _on_button_clicked(self, clicked_button: SidebarButton):
        for button in self.buttons:
            button.setChecked(False)
        clicked_button.setChecked(True)
        self.menu_clicked.emit(clicked_button.menu_id)

    def _on_account_changed(self, index: int):
        if index >= 0:
            account_manager.set_active(index)
            self.account_changed.emit(index)

    def _refresh_accounts(self):
        self.combo_empresas.blockSignals(True)
        self.combo_empresas.clear()
        accounts = account_manager.accounts
        if accounts:
            for acc in accounts:
                display = acc.ruc if self._collapsed else acc.display_name
                self.combo_empresas.addItem(display)
            self.combo_empresas.setCurrentIndex(account_manager.active_index)
        else:
            self.combo_empresas.addItem("+" if self._collapsed else "(Sin empresas)")
        self.combo_empresas.blockSignals(False)

    def refresh_accounts(self):
        self._refresh_accounts()

    def toggle_collapse(self):
        self._collapsed = not self._collapsed
        target_width = self.COLLAPSED_WIDTH if self._collapsed else self.EXPANDED_WIDTH

        # Animación suave
        self.anim = QPropertyAnimation(self, b"animWidth")
        self.anim.setDuration(200)
        self.anim.setStartValue(self._width)
        self.anim.setEndValue(target_width)
        self.anim.setEasingCurve(QEasingCurve.InOutQuad)
        self.anim.start()

        # Actualizar elementos
        self._update_collapsed_state()
        self.collapsed_changed.emit(self._collapsed)

    def _update_collapsed_state(self):
        # Toggle button
        self.btn_toggle.setText("▶" if self._collapsed else "◀")

        # Título
        if self._collapsed:
            self.title.setText("S")
            self.title.setFont(QFont("Arial", 16, QFont.Bold))
        else:
            self.title.setText("SUNAT\nAutomatizador")
            self.title.setFont(QFont("Arial", 14, QFont.Bold))

        # Label empresa
        self.empresa_label.setVisible(not self._collapsed)

        # Botones
        for btn in self.buttons:
            btn.set_collapsed(self._collapsed)

        # Secciones
        for section in self.sections:
            section.set_collapsed(self._collapsed)

        # Refrescar combo
        self._refresh_accounts()

    @property
    def is_collapsed(self) -> bool:
        return self._collapsed
