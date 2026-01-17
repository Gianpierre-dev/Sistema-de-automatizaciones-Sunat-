from PySide6.QtCore import QThread, Signal
from datetime import date
import asyncio

from src.core.scraper.browser import SunatBrowser
from src.core.scraper.auth import SunatAuth
from src.core.scraper.downloader import DocumentDownloader


class ScraperWorker(QThread):
    """Worker thread para ejecutar el scraping sin bloquear la UI."""

    # Señales
    progress = Signal(int, str)  # (porcentaje, mensaje)
    finished = Signal(bool, str)  # (exito, mensaje)
    document_found = Signal(dict)  # documento encontrado
    error = Signal(str)  # mensaje de error

    def __init__(
        self,
        modulo: int,
        fecha_desde: date,
        fecha_hasta: date,
        ruc: str = None,
        usuario: str = None,
        password: str = None,
        parent=None
    ):
        super().__init__(parent)
        self.modulo = modulo
        self.fecha_desde = fecha_desde
        self.fecha_hasta = fecha_hasta
        self.ruc = ruc
        self.usuario = usuario
        self.password = password
        self._is_cancelled = False

    def run(self):
        """Ejecuta el proceso de descarga en un hilo separado."""
        asyncio.run(self._run_async())

    async def _run_async(self):
        """Proceso async de descarga."""
        browser = SunatBrowser()

        try:
            self.progress.emit(0, "Iniciando navegador...")
            page = await browser.start(headless=True)

            if self._is_cancelled:
                return

            # Login
            self.progress.emit(10, "Conectando con SUNAT...")
            auth = SunatAuth(page)
            logged_in = await auth.login(self.ruc, self.usuario, self.password)

            if not logged_in:
                self.error.emit("Error de autenticación con SUNAT")
                self.finished.emit(False, "Error de autenticación")
                return

            if self._is_cancelled:
                return

            # Descargar documentos
            self.progress.emit(20, "Buscando documentos...")
            downloader = DocumentDownloader(page)

            def on_progress(percent, message):
                # Mapear progreso de 20-100
                mapped_percent = 20 + int(percent * 0.8)
                self.progress.emit(mapped_percent, message)

            documentos = await downloader.descargar_documentos(
                modulo=self.modulo,
                fecha_desde=self.fecha_desde,
                fecha_hasta=self.fecha_hasta,
                on_progress=on_progress
            )

            # Emitir documentos encontrados
            for doc in documentos:
                self.document_found.emit(doc)

            self.progress.emit(100, f"Completado: {len(documentos)} documentos")
            self.finished.emit(True, f"Se descargaron {len(documentos)} documentos")

        except Exception as e:
            self.error.emit(str(e))
            self.finished.emit(False, str(e))

        finally:
            await browser.close()

    def cancel(self):
        """Cancela el proceso de descarga."""
        self._is_cancelled = True
