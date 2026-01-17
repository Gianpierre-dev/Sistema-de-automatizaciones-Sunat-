from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFrame, QFormLayout,
    QMessageBox, QFileDialog, QGroupBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from src.config import settings


class ConfiguracionView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._load_config()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Título
        title = QLabel("Configuración")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        layout.addWidget(title)

        # Grupo: Credenciales SUNAT
        group_sunat = QGroupBox("Credenciales SUNAT (Clave SOL)")
        group_sunat.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ddd;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 5px;
            }
        """)
        form_sunat = QFormLayout(group_sunat)
        form_sunat.setContentsMargins(20, 30, 20, 20)
        form_sunat.setSpacing(15)

        self.txt_ruc = QLineEdit()
        self.txt_ruc.setPlaceholderText("Ej: 20123456789")
        self.txt_ruc.setMaxLength(11)
        form_sunat.addRow("RUC:", self.txt_ruc)

        self.txt_usuario = QLineEdit()
        self.txt_usuario.setPlaceholderText("Usuario SOL")
        form_sunat.addRow("Usuario:", self.txt_usuario)

        self.txt_password = QLineEdit()
        self.txt_password.setPlaceholderText("Contraseña SOL")
        self.txt_password.setEchoMode(QLineEdit.Password)
        form_sunat.addRow("Contraseña:", self.txt_password)

        # Botón para probar conexión
        btn_test = QPushButton("🔗 Probar Conexión")
        btn_test.clicked.connect(self._test_connection)
        form_sunat.addRow("", btn_test)

        layout.addWidget(group_sunat)

        # Grupo: Directorio de datos
        group_data = QGroupBox("Almacenamiento")
        form_data = QFormLayout(group_data)
        form_data.setContentsMargins(20, 30, 20, 20)
        form_data.setSpacing(15)

        dir_layout = QHBoxLayout()
        self.txt_data_dir = QLineEdit()
        self.txt_data_dir.setReadOnly(True)
        dir_layout.addWidget(self.txt_data_dir)

        btn_browse = QPushButton("📁 Examinar")
        btn_browse.clicked.connect(self._browse_directory)
        dir_layout.addWidget(btn_browse)

        form_data.addRow("Directorio de datos:", dir_layout)

        layout.addWidget(group_data)

        # Botones de acción
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        btn_cancel = QPushButton("Cancelar")
        btn_cancel.setMinimumWidth(100)
        btn_cancel.clicked.connect(self._load_config)
        buttons_layout.addWidget(btn_cancel)

        btn_save = QPushButton("💾 Guardar")
        btn_save.setMinimumWidth(100)
        btn_save.setStyleSheet("""
            QPushButton {
                background-color: #0066cc;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0055aa; }
        """)
        btn_save.clicked.connect(self._save_config)
        buttons_layout.addWidget(btn_save)

        layout.addLayout(buttons_layout)
        layout.addStretch()

    def _load_config(self):
        """Carga la configuración actual."""
        self.txt_ruc.setText(settings.sunat_ruc)
        self.txt_usuario.setText(settings.sunat_user)
        self.txt_password.setText(settings.sunat_password)
        self.txt_data_dir.setText(str(settings.data_dir))

    def _save_config(self):
        """Guarda la configuración en el archivo .env."""
        try:
            env_content = f"""# Credenciales SUNAT (Clave SOL)
SUNAT_RUC={self.txt_ruc.text()}
SUNAT_USER={self.txt_usuario.text()}
SUNAT_PASSWORD={self.txt_password.text()}

# Configuración de la aplicación
APP_DEBUG=false
DATA_DIR={self.txt_data_dir.text()}
"""
            from src.config import BASE_DIR
            env_path = BASE_DIR / ".env"

            with open(env_path, "w") as f:
                f.write(env_content)

            QMessageBox.information(
                self,
                "Configuración guardada",
                "La configuración se ha guardado correctamente.\n"
                "Reinicia la aplicación para aplicar los cambios."
            )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Error al guardar la configuración:\n{str(e)}"
            )

    def _browse_directory(self):
        """Abre diálogo para seleccionar directorio de datos."""
        directory = QFileDialog.getExistingDirectory(
            self,
            "Seleccionar directorio de datos",
            self.txt_data_dir.text()
        )
        if directory:
            self.txt_data_dir.setText(directory)

    def _test_connection(self):
        """Prueba la conexión con SUNAT."""
        if not self.txt_ruc.text() or not self.txt_usuario.text() or not self.txt_password.text():
            QMessageBox.warning(
                self,
                "Datos incompletos",
                "Por favor, ingresa RUC, usuario y contraseña."
            )
            return

        QMessageBox.information(
            self,
            "En desarrollo",
            "La prueba de conexión está en desarrollo."
        )
