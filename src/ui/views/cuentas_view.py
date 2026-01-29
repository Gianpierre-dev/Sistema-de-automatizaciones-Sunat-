from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QDialog, QFormLayout,
    QDialogButtonBox, QMessageBox, QSizePolicy,
    QScrollArea, QFrame, QSpacerItem
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from src.data.accounts import account_manager, Account


class AccountDialog(QDialog):
    """Dialog to add or edit an account."""

    def __init__(self, account: Account = None, parent=None):
        super().__init__(parent)
        self.account = account
        self.setWindowTitle("Editar cuenta" if account else "Nueva cuenta")
        self.setMinimumWidth(420)
        self.setStyleSheet("QDialog { background-color: #FFFFFF; }")
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(24, 24, 24, 24)

        # Title
        title = QLabel("Editar cuenta" if self.account else "Agregar cuenta")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color: #111827; border: none;")
        layout.addWidget(title)

        subtitle = QLabel("Ingresa las credenciales de Clave SOL")
        subtitle.setStyleSheet("color: #6B7280; font-size: 12px; border: none;")
        layout.addWidget(subtitle)

        # Form
        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignRight)

        self.txt_nombre = QLineEdit()
        self.txt_nombre.setPlaceholderText("Ej: Mi Empresa SAC (opcional)")
        form.addRow("Nombre:", self.txt_nombre)

        self.txt_ruc = QLineEdit()
        self.txt_ruc.setPlaceholderText("11 digitos")
        self.txt_ruc.setMaxLength(11)
        form.addRow("RUC:", self.txt_ruc)

        self.txt_usuario = QLineEdit()
        self.txt_usuario.setPlaceholderText("Usuario SOL")
        form.addRow("Usuario:", self.txt_usuario)

        # Password with toggle
        pass_widget = QWidget()
        pass_layout = QHBoxLayout(pass_widget)
        pass_layout.setContentsMargins(0, 0, 0, 0)
        pass_layout.setSpacing(8)

        self.txt_password = QLineEdit()
        self.txt_password.setPlaceholderText("Contrasena SOL")
        self.txt_password.setEchoMode(QLineEdit.Password)
        pass_layout.addWidget(self.txt_password)

        self.btn_toggle_pass = QPushButton("Ver")
        self.btn_toggle_pass.setFixedWidth(50)
        self.btn_toggle_pass.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: 1px solid #D1D5DB;
                color: #6B7280;
                font-size: 11px;
                padding: 4px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #F3F4F6; }
        """)
        self.btn_toggle_pass.clicked.connect(self._toggle_password)
        pass_layout.addWidget(self.btn_toggle_pass)

        form.addRow("Contrasena:", pass_widget)

        layout.addLayout(form)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        btn_layout.addStretch()

        btn_cancel = QPushButton("Cancelar")
        btn_cancel.setMinimumWidth(90)
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancel)

        btn_save = QPushButton("Guardar")
        btn_save.setMinimumWidth(90)
        btn_save.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: #FFFFFF;
                border: none;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #1D4ED8; }
        """)
        btn_save.clicked.connect(self._on_save)
        btn_layout.addWidget(btn_save)

        layout.addLayout(btn_layout)

        # Load data if editing
        if self.account:
            self.txt_nombre.setText(self.account.nombre)
            self.txt_ruc.setText(self.account.ruc)
            self.txt_usuario.setText(self.account.usuario)
            self.txt_password.setText(self.account.password)

    def _toggle_password(self):
        if self.txt_password.echoMode() == QLineEdit.Password:
            self.txt_password.setEchoMode(QLineEdit.Normal)
            self.btn_toggle_pass.setText("Ocultar")
        else:
            self.txt_password.setEchoMode(QLineEdit.Password)
            self.btn_toggle_pass.setText("Ver")

    def _on_save(self):
        ruc = self.txt_ruc.text().strip()
        usuario = self.txt_usuario.text().strip()
        password = self.txt_password.text()

        if not ruc or not usuario or not password:
            QMessageBox.warning(self, "Datos incompletos", "RUC, usuario y contrasena son obligatorios.")
            return

        if len(ruc) != 11 or not ruc.isdigit():
            QMessageBox.warning(self, "RUC invalido", "El RUC debe tener 11 digitos.")
            return

        self.accept()

    def get_data(self) -> dict:
        return {
            "nombre": self.txt_nombre.text().strip(),
            "ruc": self.txt_ruc.text().strip(),
            "usuario": self.txt_usuario.text().strip(),
            "password": self.txt_password.text(),
        }


class AccountCard(QFrame):
    """Single account card widget."""

    edit_clicked = Signal(int)
    delete_clicked = Signal(int)
    card_clicked = Signal(int)

    def __init__(self, account: Account, index: int, is_active: bool, parent=None):
        super().__init__(parent)
        self.index = index
        self.setCursor(Qt.PointingHandCursor)

        active_border = "border-left: 3px solid #2563EB;" if is_active else "border-left: 3px solid transparent;"
        self.setStyleSheet(f"""
            AccountCard {{
                background-color: #FFFFFF;
                border: 1px solid #E5E7EB;
                border-radius: 8px;
                {active_border}
            }}
            AccountCard:hover {{
                background-color: #F9FAFB;
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 14, 12, 14)
        layout.setSpacing(12)

        # Info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)

        name_label = QLabel(account.nombre or account.ruc)
        name_label.setFont(QFont("Segoe UI", 13, QFont.Bold))
        name_label.setStyleSheet("color: #111827; border: none;")
        info_layout.addWidget(name_label)

        details = QLabel(f"RUC: {account.ruc}  |  Usuario: {account.usuario}")
        details.setStyleSheet("color: #6B7280; font-size: 12px; border: none;")
        info_layout.addWidget(details)

        layout.addLayout(info_layout)
        layout.addStretch()

        # Active badge
        if is_active:
            badge = QLabel("Activa")
            badge.setStyleSheet("""
                background-color: #DBEAFE;
                color: #1D4ED8;
                font-size: 11px;
                font-weight: 600;
                padding: 3px 8px;
                border-radius: 4px;
                border: none;
            """)
            layout.addWidget(badge)

        # Edit button
        btn_edit = QPushButton("Editar")
        btn_edit.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: 1px solid #D1D5DB;
                color: #374151;
                font-size: 12px;
                padding: 4px 10px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #F3F4F6; }
        """)
        btn_edit.setCursor(Qt.PointingHandCursor)
        btn_edit.clicked.connect(lambda: self.edit_clicked.emit(self.index))
        layout.addWidget(btn_edit)

        # Delete button
        btn_delete = QPushButton("Eliminar")
        btn_delete.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: 1px solid #FCA5A5;
                color: #DC2626;
                font-size: 12px;
                padding: 4px 10px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #FEF2F2; }
        """)
        btn_delete.setCursor(Qt.PointingHandCursor)
        btn_delete.clicked.connect(lambda: self.delete_clicked.emit(self.index))
        layout.addWidget(btn_delete)

    def mousePressEvent(self, event):
        self.card_clicked.emit(self.index)
        super().mousePressEvent(event)


class CuentasView(QWidget):
    accounts_updated = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._load_accounts()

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

        self.cards_layout = QVBoxLayout(content)
        self.cards_layout.setContentsMargins(24, 24, 24, 24)
        self.cards_layout.setSpacing(12)

        # Title
        title = QLabel("Cuentas")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet("color: #111827;")
        self.cards_layout.addWidget(title)

        subtitle = QLabel("Gestiona tus credenciales de Clave SOL")
        subtitle.setStyleSheet("color: #6B7280; font-size: 13px;")
        self.cards_layout.addWidget(subtitle)
        self.cards_layout.addSpacing(8)

        # Placeholder for account cards
        self.accounts_container = QVBoxLayout()
        self.accounts_container.setSpacing(8)
        self.cards_layout.addLayout(self.accounts_container)

        # Add button
        self.btn_add = QPushButton("+ Agregar cuenta")
        self.btn_add.setMinimumHeight(48)
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: 2px dashed #D1D5DB;
                color: #6B7280;
                font-size: 13px;
                font-weight: 500;
                border-radius: 8px;
            }
            QPushButton:hover {
                border-color: #2563EB;
                color: #2563EB;
                background-color: #EFF6FF;
            }
        """)
        self.btn_add.clicked.connect(self._on_add)
        self.cards_layout.addWidget(self.btn_add)

        self.cards_layout.addStretch()

        scroll.setWidget(container)
        outer.addWidget(scroll)

    def _load_accounts(self):
        # Clear existing cards
        while self.accounts_container.count():
            item = self.accounts_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        accounts = account_manager.accounts
        active_idx = account_manager.active_index

        if not accounts:
            empty = QLabel("No hay cuentas configuradas.\nAgrega una cuenta de Clave SOL para empezar.")
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet("""
                color: #9CA3AF;
                font-size: 14px;
                padding: 40px;
                background-color: #F9FAFB;
                border: 1px solid #E5E7EB;
                border-radius: 8px;
            """)
            self.accounts_container.addWidget(empty)
            return

        for i, acc in enumerate(accounts):
            card = AccountCard(acc, i, is_active=(i == active_idx))
            card.edit_clicked.connect(self._on_edit)
            card.delete_clicked.connect(self._on_delete)
            card.card_clicked.connect(self._on_select)
            self.accounts_container.addWidget(card)

    def _on_add(self):
        dialog = AccountDialog(parent=self)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            account_manager.add(
                ruc=data["ruc"],
                usuario=data["usuario"],
                password=data["password"],
                nombre=data["nombre"],
            )
            self._load_accounts()
            self.accounts_updated.emit()

    def _on_edit(self, index: int):
        account = account_manager.get(index)
        if not account:
            return
        dialog = AccountDialog(account=account, parent=self)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            account_manager.update(
                index=index,
                ruc=data["ruc"],
                usuario=data["usuario"],
                password=data["password"],
                nombre=data["nombre"],
            )
            self._load_accounts()
            self.accounts_updated.emit()

    def _on_delete(self, index: int):
        account = account_manager.get(index)
        if not account:
            return
        reply = QMessageBox.question(
            self,
            "Confirmar",
            f"Eliminar {account.display_name}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            account_manager.remove(index)
            self._load_accounts()
            self.accounts_updated.emit()

    def _on_select(self, index: int):
        account_manager.set_active(index)
        self._load_accounts()
        self.accounts_updated.emit()
