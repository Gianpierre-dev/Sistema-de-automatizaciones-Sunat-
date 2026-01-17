from PySide6.QtWidgets import QMessageBox
from src.ui.views.base_view import BaseDocumentView


class FacturasView(BaseDocumentView):
    """Vista para el módulo de facturas (emitidas y recibidas)."""

    def __init__(self, modulo: int, titulo: str, parent=None):
        super().__init__(modulo, titulo, parent)

    def _on_descargar(self):
        """Inicia la descarga de facturas desde SUNAT."""
        fecha_desde = self.date_desde.date().toPython()
        fecha_hasta = self.date_hasta.date().toPython()

        reply = QMessageBox.question(
            self,
            "Confirmar descarga",
            f"¿Descargar {self.titulo.lower()} desde {fecha_desde} hasta {fecha_hasta}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )

        if reply == QMessageBox.Yes:
            # TODO: Iniciar worker de descarga
            self.set_progress(0, "Iniciando descarga...")
            QMessageBox.information(
                self,
                "En desarrollo",
                "La funcionalidad de descarga está en desarrollo."
            )

    def _on_filtrar(self):
        """Filtra los documentos según los criterios."""
        # TODO: Implementar filtrado
        pass
