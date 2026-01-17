from lxml import etree
from datetime import datetime
from pathlib import Path
from typing import Optional
import zipfile
import io


# Namespaces UBL 2.1 SUNAT
NAMESPACES = {
    'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2',
    'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2',
    'ext': 'urn:oasis:names:specification:ubl:schema:xsd:CommonExtensionComponents-2',
    'ds': 'http://www.w3.org/2000/09/xmldsig#',
    'inv': 'urn:oasis:names:specification:ubl:schema:xsd:Invoice-2',
    'cn': 'urn:oasis:names:specification:ubl:schema:xsd:CreditNote-2',
    'dn': 'urn:oasis:names:specification:ubl:schema:xsd:DebitNote-2',
}


class UBLParser:
    """Parser para documentos XML UBL 2.1 de SUNAT."""

    def __init__(self, xml_content: bytes | str):
        if isinstance(xml_content, str):
            xml_content = xml_content.encode('utf-8')
        self.tree = etree.fromstring(xml_content)

    @classmethod
    def from_file(cls, file_path: str | Path) -> 'UBLParser':
        """Crea un parser desde un archivo XML."""
        path = Path(file_path)

        if path.suffix.lower() == '.zip':
            # Extraer XML del ZIP
            with zipfile.ZipFile(path, 'r') as zf:
                for name in zf.namelist():
                    if name.endswith('.xml') or name.endswith('.XML'):
                        xml_content = zf.read(name)
                        return cls(xml_content)
            raise ValueError("No se encontró archivo XML en el ZIP")

        with open(path, 'rb') as f:
            return cls(f.read())

    def _xpath(self, expr: str) -> list:
        """Ejecuta una expresión XPath."""
        return self.tree.xpath(expr, namespaces=NAMESPACES)

    def _xpath_text(self, expr: str) -> Optional[str]:
        """Obtiene el texto de una expresión XPath."""
        result = self._xpath(expr)
        if result:
            if hasattr(result[0], 'text'):
                return result[0].text
            return str(result[0])
        return None

    # Datos del documento
    @property
    def tipo_documento(self) -> Optional[str]:
        """Tipo de documento (01=Factura, 03=Boleta, 07=NC, 08=ND)."""
        return self._xpath_text('//cbc:InvoiceTypeCode/text()') or \
               self._xpath_text('//cbc:CreditNoteTypeCode/text()') or \
               self._xpath_text('//cbc:DebitNoteTypeCode/text()')

    @property
    def serie_numero(self) -> tuple[Optional[str], Optional[str]]:
        """Retorna (serie, numero) del documento."""
        id_doc = self._xpath_text('//cbc:ID/text()')
        if id_doc and '-' in id_doc:
            parts = id_doc.split('-', 1)
            return parts[0], parts[1]
        return None, None

    @property
    def fecha_emision(self) -> Optional[datetime]:
        """Fecha de emisión del documento."""
        fecha_str = self._xpath_text('//cbc:IssueDate/text()')
        if fecha_str:
            return datetime.strptime(fecha_str, '%Y-%m-%d')
        return None

    # Datos del emisor
    @property
    def emisor_ruc(self) -> Optional[str]:
        """RUC del emisor."""
        return self._xpath_text('//cac:AccountingSupplierParty//cbc:ID/text()')

    @property
    def emisor_razon_social(self) -> Optional[str]:
        """Razón social del emisor."""
        return self._xpath_text('//cac:AccountingSupplierParty//cbc:RegistrationName/text()')

    # Datos del receptor
    @property
    def receptor_ruc(self) -> Optional[str]:
        """RUC del receptor."""
        return self._xpath_text('//cac:AccountingCustomerParty//cbc:ID/text()')

    @property
    def receptor_razon_social(self) -> Optional[str]:
        """Razón social del receptor."""
        return self._xpath_text('//cac:AccountingCustomerParty//cbc:RegistrationName/text()')

    # Montos
    @property
    def moneda(self) -> Optional[str]:
        """Código de moneda (PEN, USD, etc)."""
        return self._xpath_text('//cbc:DocumentCurrencyCode/text()')

    @property
    def monto_total(self) -> float:
        """Monto total del documento."""
        total = self._xpath_text('//cac:LegalMonetaryTotal/cbc:PayableAmount/text()')
        return float(total) if total else 0.0

    @property
    def monto_gravado(self) -> float:
        """Monto gravado (base imponible)."""
        gravado = self._xpath_text('//cac:LegalMonetaryTotal/cbc:LineExtensionAmount/text()')
        return float(gravado) if gravado else 0.0

    @property
    def monto_igv(self) -> float:
        """Monto del IGV."""
        igv = self._xpath_text('//cac:TaxTotal/cbc:TaxAmount/text()')
        return float(igv) if igv else 0.0

    def to_dict(self) -> dict:
        """Convierte el documento a un diccionario."""
        serie, numero = self.serie_numero
        return {
            'tipo_documento': self.tipo_documento,
            'serie': serie,
            'numero': numero,
            'fecha_emision': self.fecha_emision,
            'emisor_ruc': self.emisor_ruc,
            'emisor_razon_social': self.emisor_razon_social,
            'receptor_ruc': self.receptor_ruc,
            'receptor_razon_social': self.receptor_razon_social,
            'moneda': self.moneda,
            'monto_total': self.monto_total,
            'monto_gravado': self.monto_gravado,
            'monto_igv': self.monto_igv,
        }
