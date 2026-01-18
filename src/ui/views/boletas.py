from src.ui.views.base_view import BaseDocumentView


class BoletasView(BaseDocumentView):
    """Vista para el módulo de boletas (emitidas y recibidas)."""

    def __init__(self, modulo: int, titulo: str, parent=None):
        super().__init__(modulo, titulo, parent)
