import os
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    # SUNAT Credentials
    sunat_ruc: str = ""
    sunat_user: str = ""
    sunat_password: str = ""

    # App Config
    app_debug: bool = False
    data_dir: Path = BASE_DIR / "data"
    db_path: Path = BASE_DIR / "sunat.db"

    # SUNAT URLs
    sunat_menu_url: str = "https://e-menu.sunat.gob.pe/cl-ti-itmenu/MenuInternet.htm"
    sunat_login_url: str = "https://api-seguridad.sunat.gob.pe/v1/clientessol/59d39217-c025-4de5-b342-393b0f4630ab/oauth2/loginMenuSol"
    sunat_consulta_url: str = "https://ww1.sunat.gob.pe/ol-ti-itconsultaunificadalibre/consultaUnificadaLibre/consulta"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()


# Tipos de documentos
class TipoDocumento:
    FACTURA = "01"
    BOLETA = "03"
    NOTA_CREDITO = "07"
    NOTA_DEBITO = "08"
    GUIA_REMISION = "09"
    GUIA_TRANSPORTISTA = "31"


# Módulos del sistema
MODULOS = {
    1: {"nombre": "Facturas Emitidas", "tipo": "factura", "direccion": "emitida"},
    2: {"nombre": "Facturas Recibidas", "tipo": "factura", "direccion": "recibida"},
    3: {"nombre": "Boletas Emitidas", "tipo": "boleta", "direccion": "emitida"},
    4: {"nombre": "Boletas Recibidas", "tipo": "boleta", "direccion": "recibida"},
    5: {"nombre": "Guías de Remisión Emitidas", "tipo": "guia_remision", "direccion": "emitida"},
    6: {"nombre": "Guías de Remisión Recibidas", "tipo": "guia_remision", "direccion": "recibida"},
    7: {"nombre": "Guías Transportista Emitidas", "tipo": "guia_transportista", "direccion": "emitida"},
    8: {"nombre": "Guías Transportista Recibidas", "tipo": "guia_transportista", "direccion": "recibida"},
}
