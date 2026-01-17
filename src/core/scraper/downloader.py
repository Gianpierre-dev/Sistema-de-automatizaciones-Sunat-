from playwright.async_api import Page
from datetime import date, datetime
from pathlib import Path
from typing import List, Optional
import asyncio

from src.config import settings, MODULOS


class DocumentDownloader:
    """Descarga documentos desde el portal de SUNAT."""

    CONSULTA_URL = "https://ww1.sunat.gob.pe/ol-ti-itconsultaunificadalibre/consultaUnificadaLibre/consulta"

    def __init__(self, page: Page):
        self.page = page
        self.download_path = settings.data_dir

    async def descargar_documentos(
        self,
        modulo: int,
        fecha_desde: date,
        fecha_hasta: date,
        on_progress: callable = None
    ) -> List[dict]:
        """
        Descarga documentos de un módulo específico.

        Args:
            modulo: Número de módulo (1-8)
            fecha_desde: Fecha de inicio
            fecha_hasta: Fecha de fin
            on_progress: Callback para reportar progreso

        Returns:
            Lista de documentos descargados
        """
        if modulo not in MODULOS:
            raise ValueError(f"Módulo inválido: {modulo}")

        modulo_info = MODULOS[modulo]
        documentos = []

        try:
            # Navegar a la consulta
            await self.page.goto(self.CONSULTA_URL)
            await self.page.wait_for_load_state("networkidle")

            # Configurar filtros de búsqueda
            await self._configurar_filtros(modulo_info, fecha_desde, fecha_hasta)

            # Ejecutar búsqueda
            await self._ejecutar_busqueda()

            # Obtener lista de documentos
            documentos = await self._obtener_documentos()

            total = len(documentos)

            # Descargar cada documento
            for i, doc in enumerate(documentos):
                if on_progress:
                    on_progress(int((i / total) * 100), f"Descargando {i+1} de {total}")

                await self._descargar_documento(doc, modulo_info)

            if on_progress:
                on_progress(100, f"Completado: {total} documentos")

        except Exception as e:
            print(f"Error en descarga: {e}")
            raise

        return documentos

    async def _configurar_filtros(self, modulo_info: dict, fecha_desde: date, fecha_hasta: date):
        """Configura los filtros de búsqueda en el formulario."""
        # Seleccionar tipo de documento
        tipo = modulo_info["tipo"]
        direccion = modulo_info["direccion"]

        # TODO: Implementar selección de filtros según el tipo de documento
        # Esto depende de la estructura específica del portal SUNAT

        # Configurar fechas
        fecha_desde_str = fecha_desde.strftime("%d/%m/%Y")
        fecha_hasta_str = fecha_hasta.strftime("%d/%m/%Y")

        # Ingresar fecha desde
        fecha_desde_input = await self.page.query_selector('input[name*="fechaDesde"], #fechaDesde')
        if fecha_desde_input:
            await fecha_desde_input.fill(fecha_desde_str)

        # Ingresar fecha hasta
        fecha_hasta_input = await self.page.query_selector('input[name*="fechaHasta"], #fechaHasta')
        if fecha_hasta_input:
            await fecha_hasta_input.fill(fecha_hasta_str)

    async def _ejecutar_busqueda(self):
        """Ejecuta la búsqueda de documentos."""
        btn_buscar = await self.page.query_selector('button[type="submit"], #btnBuscar, .btn-buscar')
        if btn_buscar:
            await btn_buscar.click()
            await self.page.wait_for_load_state("networkidle")

    async def _obtener_documentos(self) -> List[dict]:
        """Obtiene la lista de documentos de la tabla de resultados."""
        documentos = []

        # Buscar filas de la tabla de resultados
        rows = await self.page.query_selector_all('table.resultado tbody tr, #tablaResultados tr')

        for row in rows:
            try:
                cells = await row.query_selector_all('td')
                if len(cells) >= 5:
                    doc = {
                        "serie": await cells[0].inner_text(),
                        "numero": await cells[1].inner_text(),
                        "fecha": await cells[2].inner_text(),
                        "ruc_tercero": await cells[3].inner_text(),
                        "monto": await cells[4].inner_text(),
                        "row_element": row
                    }
                    documentos.append(doc)
            except Exception:
                continue

        return documentos

    async def _descargar_documento(self, doc: dict, modulo_info: dict):
        """Descarga un documento específico (XML y PDF)."""
        # Crear directorio de destino
        tipo = modulo_info["tipo"]
        direccion = modulo_info["direccion"]
        destino = self.download_path / tipo / direccion
        destino.mkdir(parents=True, exist_ok=True)

        try:
            row = doc.get("row_element")
            if not row:
                return

            # Buscar botón de descarga
            btn_download = await row.query_selector('a[href*="download"], button.download, .btn-descargar')
            if btn_download:
                # Configurar descarga
                async with self.page.expect_download() as download_info:
                    await btn_download.click()

                download = await download_info.value
                filename = download.suggested_filename or f"{doc['serie']}-{doc['numero']}.zip"
                await download.save_as(destino / filename)

        except Exception as e:
            print(f"Error descargando {doc.get('serie', 'unknown')}: {e}")
