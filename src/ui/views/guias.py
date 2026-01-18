from src.ui.views.base_view import BaseDocumentView


class GuiasRemisionView(BaseDocumentView):
    """Vista para el módulo de guías de remisión."""

    def __init__(self, modulo: int, titulo: str, parent=None):
        super().__init__(modulo, titulo, parent)


class GuiasTransportistaView(BaseDocumentView):
    """Vista para el módulo de guías de transportista."""

    def __init__(self, modulo: int, titulo: str, parent=None):
        super().__init__(modulo, titulo, parent)
