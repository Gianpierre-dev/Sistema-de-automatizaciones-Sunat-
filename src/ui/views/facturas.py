from src.ui.views.base_view import BaseDocumentView


class FacturasView(BaseDocumentView):
    """Vista para el módulo de facturas (emitidas y recibidas)."""

    def __init__(self, modulo: int, titulo: str, parent=None):
        super().__init__(modulo, titulo, parent)
