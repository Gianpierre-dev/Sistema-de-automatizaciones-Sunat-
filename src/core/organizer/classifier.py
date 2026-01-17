from pathlib import Path
from datetime import datetime
from typing import Optional
import shutil

from src.config import settings
from src.core.parser.ubl import UBLParser


class DocumentClassifier:
    """Clasifica y organiza documentos descargados."""

    def __init__(self, base_path: Path = None):
        self.base_path = base_path or settings.data_dir

    def clasificar_documento(self, archivo: Path, ruc_empresa: str) -> Optional[Path]:
        """
        Clasifica un documento y lo mueve a la carpeta correspondiente.

        Args:
            archivo: Ruta del archivo a clasificar
            ruc_empresa: RUC de la empresa propietaria

        Returns:
            Nueva ruta del archivo o None si hay error
        """
        try:
            # Parsear el documento
            parser = UBLParser.from_file(archivo)
            data = parser.to_dict()

            # Determinar tipo de documento
            tipo = self._get_tipo_carpeta(data['tipo_documento'])

            # Determinar dirección (emitida/recibida)
            if data['emisor_ruc'] == ruc_empresa:
                direccion = "emitidas"
            else:
                direccion = "recibidas"

            # Crear estructura de carpetas: data/{ruc}/{tipo}/{direccion}/{año}/{mes}/
            fecha = data['fecha_emision'] or datetime.now()
            destino = (
                self.base_path /
                ruc_empresa /
                tipo /
                direccion /
                str(fecha.year) /
                f"{fecha.month:02d}"
            )
            destino.mkdir(parents=True, exist_ok=True)

            # Generar nombre de archivo
            serie = data['serie'] or 'XX00'
            numero = data['numero'] or '00000000'
            nuevo_nombre = f"{serie}-{numero}{archivo.suffix}"
            nueva_ruta = destino / nuevo_nombre

            # Mover archivo
            shutil.move(str(archivo), str(nueva_ruta))

            return nueva_ruta

        except Exception as e:
            print(f"Error clasificando {archivo}: {e}")
            return None

    def _get_tipo_carpeta(self, tipo_doc: str) -> str:
        """Retorna el nombre de carpeta según el tipo de documento."""
        tipos = {
            '01': 'facturas',
            '03': 'boletas',
            '07': 'notas_credito',
            '08': 'notas_debito',
            '09': 'guias_remision',
            '31': 'guias_transportista',
        }
        return tipos.get(tipo_doc, 'otros')

    def organizar_directorio(self, directorio: Path, ruc_empresa: str) -> dict:
        """
        Organiza todos los documentos de un directorio.

        Args:
            directorio: Directorio a procesar
            ruc_empresa: RUC de la empresa

        Returns:
            Diccionario con estadísticas del proceso
        """
        stats = {
            'procesados': 0,
            'exitosos': 0,
            'errores': 0,
            'archivos': []
        }

        # Buscar archivos XML y ZIP
        for ext in ['*.xml', '*.XML', '*.zip', '*.ZIP']:
            for archivo in directorio.glob(ext):
                stats['procesados'] += 1
                nueva_ruta = self.clasificar_documento(archivo, ruc_empresa)

                if nueva_ruta:
                    stats['exitosos'] += 1
                    stats['archivos'].append(str(nueva_ruta))
                else:
                    stats['errores'] += 1

        return stats
