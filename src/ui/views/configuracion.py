from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFormLayout,
    QMessageBox, QFileDialog, QListWidget,
    QListWidgetItem, QDialog, QDialogButtonBox, QSizePolicy,
    QScrollArea, QFrame
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from src.config import settings
from src.data.accounts import account_manager, Account


class AccountDialog(QDialog):
    """Diálogo para agregar/editar una empresa."""

    def __init__(self, account: Account = None, parent=None):
        super().__init__(parent)
        self.account = account
        self.setWindowTitle("Editar Empresa" if account else "Nueva Empresa")
        self.setMinimumWidth(400)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form = QFormLayout()
        form.setSpacing(12)

        self.txt_nombre = QLineEdit()
        self.txt_nombre.setPlaceholderText("Nombre de la empresa (opcional)")
        form.addRow("Nombre:", self.txt_nombre)

        self.txt_ruc = QLineEdit()
        self.txt_ruc.setPlaceholderText("Ej: 20123456789")
        self.txt_ruc.setMaxLength(11)
        form.addRow("RUC:", self.txt_ruc)

        self.txt_usuario = QLineEdit()
        self.txt_usuario.setPlaceholderText("Usuario SOL")
        form.addRow("Usuario:", self.txt_usuario)

        self.txt_password = QLineEdit()
        self.txt_password.setPlaceholderText("Contraseña SOL")
        self.txt_password.setEchoMode(QLineEdit.Password)
        form.addRow("Contraseña:", self.txt_password)

        layout.addLayout(form)

        # Botones
        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self._on_save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        # Cargar datos si es edición
        if self.account:
            self.txt_nombre.setText(self.account.nombre)
            self.txt_ruc.setText(self.account.ruc)
            self.txt_usuario.setText(self.account.usuario)
            self.txt_password.setText(self.account.password)

    def _on_save(self):
        ruc = self.txt_ruc.text().strip()
        usuario = self.txt_usuario.text().strip()
        password = self.txt_password.text()

        if not ruc or not usuario or not password:
            QMessageBox.warning(self, "Datos incompletos", "RUC, usuario y contraseña son obligatorios.")
            return

        if len(ruc) != 11 or not ruc.isdigit():
            QMessageBox.warning(self, "RUC inválido", "El RUC debe tener 11 dígitos.")
            return

        self.accept()

    def get_data(self) -> dict:
        return {
            "nombre": self.txt_nombre.text().strip(),
            "ruc": self.txt_ruc.text().strip(),
            "usuario": self.txt_usuario.text().strip(),
            "password": self.txt_password.text()
        }


class SectionHeader(QWidget):
    """Header de sección con título claro."""
    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 5)

        label = QLabel(title)
        label.setFont(QFont("Arial", 12, QFont.Bold))
        label.setStyleSheet("color: #aaa;")
        layout.addWidget(label)

        # Línea separadora
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: #444;")
        layout.addWidget(line, 1)


class ConfiguracionView(QWidget):
    accounts_updated = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._setup_ui()
        self._load_accounts()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(15)

        # Título
        title = QLabel("Configuración")
        title.setFont(QFont("Arial", 22, QFont.Bold))
        layout.addWidget(title)

        # ===== SECCIÓN: EMPRESAS =====
        layout.addWidget(SectionHeader("EMPRESAS (CLAVE SOL)"))

        # Lista de empresas
        self.list_empresas = QListWidget()
        self.list_empresas.setMinimumHeight(180)
        self.list_empresas.setMaximumHeight(250)
        self.list_empresas.setAlternatingRowColors(True)
        self.list_empresas.itemDoubleClicked.connect(self._on_edit_account)
        layout.addWidget(self.list_empresas)

        # Botones de gestión
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        btn_agregar = QPushButton("+ AGREGAR")
        btn_agregar.setMinimumHeight(35)
        btn_agregar.clicked.connect(self._on_add_account)
        btn_layout.addWidget(btn_agregar)

        btn_editar = QPushButton("EDITAR")
        btn_editar.setMinimumHeight(35)
        btn_editar.clicked.connect(self._on_edit_account)
        btn_layout.addWidget(btn_editar)

        btn_eliminar = QPushButton("ELIMINAR")
        btn_eliminar.setMinimumHeight(35)
        btn_eliminar.clicked.connect(self._on_delete_account)
        btn_layout.addWidget(btn_eliminar)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # Espaciador
        layout.addSpacing(20)

        # ===== SECCIÓN: ALMACENAMIENTO =====
        layout.addWidget(SectionHeader("ALMACENAMIENTO"))

        # Directorio de datos
        dir_form = QFormLayout()
        dir_form.setSpacing(10)

        dir_widget = QWidget()
        dir_layout = QHBoxLayout(dir_widget)
        dir_layout.setContentsMargins(0, 0, 0, 0)
        dir_layout.setSpacing(10)

        self.txt_data_dir = QLineEdit()
        self.txt_data_dir.setReadOnly(True)
        self.txt_data_dir.setText(str(settings.data_dir))
        self.txt_data_dir.setMinimumHeight(35)
        dir_layout.addWidget(self.txt_data_dir, 1)

        btn_browse = QPushButton("EXAMINAR")
        btn_browse.setMinimumHeight(35)
        btn_browse.setMinimumWidth(100)
        btn_browse.clicked.connect(self._browse_directory)
        dir_layout.addWidget(btn_browse)

        dir_form.addRow("Directorio:", dir_widget)
        layout.addLayout(dir_form)

        layout.addStretch()

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

    def _load_accounts(self):
        """Carga las cuentas en la lista."""
        self.list_empresas.clear()
        for acc in account_manager.accounts:
            item = QListWidgetItem(f"{acc.display_name}  •  Usuario: {acc.usuario}")
            self.list_empresas.addItem(item)

        if not account_manager.accounts:
            item = QListWidgetItem("  No hay empresas configuradas. Haz clic en AGREGAR.")
            item.setFlags(item.flags() & ~Qt.ItemIsSelectable)
            self.list_empresas.addItem(item)

    def _on_add_account(self):
        """Abre diálogo para agregar empresa."""
        dialog = AccountDialog(parent=self)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            account_manager.add(
                ruc=data["ruc"],
                usuario=data["usuario"],
                password=data["password"],
                nombre=data["nombre"]
            )
            self._load_accounts()
            self.accounts_updated.emit()
            QMessageBox.information(self, "Listo", f"Empresa {data['ruc']} agregada")

    def _on_edit_account(self):
        """Abre diálogo para editar empresa."""
        index = self.list_empresas.currentRow()
        account = account_manager.get(index)

        if not account:
            QMessageBox.warning(self, "Selección", "Selecciona una empresa para editar.")
            return

        dialog = AccountDialog(account=account, parent=self)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            account_manager.update(
                index=index,
                ruc=data["ruc"],
                usuario=data["usuario"],
                password=data["password"],
                nombre=data["nombre"]
            )
            self._load_accounts()
            self.accounts_updated.emit()
            QMessageBox.information(self, "Listo", f"Empresa {data['ruc']} actualizada")

    def _on_delete_account(self):
        """Elimina la empresa seleccionada."""
        index = self.list_empresas.currentRow()
        account = account_manager.get(index)

        if not account:
            QMessageBox.warning(self, "Selección", "Selecciona una empresa para eliminar.")
            return

        reply = QMessageBox.question(
            self,
            "Confirmar",
            f"¿Eliminar {account.display_name}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            account_manager.remove(index)
            self._load_accounts()
            self.accounts_updated.emit()

    def _browse_directory(self):
        """Abre diálogo para seleccionar directorio de datos."""
        directory = QFileDialog.getExistingDirectory(
            self,
            "Seleccionar directorio",
            self.txt_data_dir.text()
        )
        if directory:
            self.txt_data_dir.setText(directory)
