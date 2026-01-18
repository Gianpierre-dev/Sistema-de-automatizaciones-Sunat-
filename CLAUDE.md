# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Descripción del Proyecto

Sistema de automatización para la gestión de documentos tributarios electrónicos de **SUNAT** (Superintendencia Nacional de Aduanas y de Administración Tributaria). Aplicación de escritorio con PySide6 que descarga, organiza y gestiona facturas electrónicas siguiendo el estándar UBL 2.1.

## Stack Tecnológico

| Componente | Tecnología |
|------------|------------|
| UI | PySide6 + Qt Material (tema dark_blue) |
| Scraping | Playwright (async, headless Chromium) |
| Base de datos | SQLite + SQLAlchemy |
| Parser XML | lxml (UBL 2.1) |
| Configuración | python-dotenv + pydantic-settings |
| Empaquetado | PyInstaller |

## Setup Rápido

```bash
# Opción 1: Ejecutar setup automático (Windows)
setup.bat

# Opción 2: Manual
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
copy .env.example .env
```

## Comandos de Desarrollo

```bash
# Ejecutar la aplicación
python main.py

# Capturar selectores de SUNAT (abre navegador + genera código)
python scripts/codegen.py

# Probar login con credenciales de .env
python scripts/test_login.py

# Empaquetar como .exe
pyinstaller --onefile --windowed --name="SUNAT-Automatizador" main.py
```

## Arquitectura

### Estructura del Proyecto
```
src/
├── config.py               # Settings (pydantic), TipoDocumento, MODULOS
├── ui/
│   ├── main_window.py      # QStackedWidget con todas las vistas
│   ├── components/sidebar.py
│   └── views/
│       ├── base_view.py    # BaseDocumentView (template para módulos)
│       ├── dashboard.py    # Estadísticas
│       └── facturas.py, boletas.py, guias.py, configuracion.py
├── core/
│   ├── scraper/
│   │   ├── browser.py      # SunatBrowser (Playwright wrapper)
│   │   ├── auth.py         # SunatAuth (login OAuth2 Clave SOL)
│   │   └── downloader.py   # DocumentDownloader
│   ├── parser/ubl.py       # UBLParser (namespaces CBC, CAC, etc.)
│   └── organizer/classifier.py  # DocumentClassifier
└── workers/scraper_worker.py    # ScraperWorker (QThread)
scripts/
├── codegen.py              # playwright codegen para capturar selectores
└── test_login.py           # Prueba de autenticación
```

### Flujo de Datos UI ↔ Scraper
```
Vista (BaseDocumentView)
    ↓ btn_descargar.clicked
ScraperWorker (QThread)
    ↓ asyncio.run(_run_async)
SunatBrowser.start() → SunatAuth.login() → DocumentDownloader.descargar_documentos()
    ↓ Signal: progress(int, str), document_found(dict), finished(bool, str)
Vista.set_progress() / Vista.load_documents()
```

### Señales del ScraperWorker
- `progress(int, str)` - Porcentaje y mensaje
- `finished(bool, str)` - Éxito y resultado
- `document_found(dict)` - Documento individual
- `error(str)` - Mensaje de error

## Módulos del Sistema

Los módulos están definidos en `src/config.py:MODULOS`:

| ID | Tipo | Dirección |
|----|------|-----------|
| 1 | Facturas | Emitidas |
| 2 | Facturas | Recibidas |
| 3 | Boletas | Emitidas |
| 4 | Boletas | Recibidas |
| 5 | Guías de Remisión | Emitidas |
| 6 | Guías de Remisión | Recibidas |
| 7 | Guías Transportista | Emitidas |
| 8 | Guías Transportista | Recibidas |

**Tipos de documento** (`TipoDocumento`): FACTURA=01, BOLETA=03, NOTA_CREDITO=07, NOTA_DEBITO=08, GUIA_REMISION=09, GUIA_TRANSPORTISTA=31

## Flujo de Desarrollo de Selectores

Los selectores CSS de SUNAT cambian periódicamente. Para actualizarlos:

1. Ejecutar `python scripts/codegen.py`
2. Navegar por SUNAT manualmente (login, consultas, descargas)
3. Cerrar el navegador
4. Revisar `scripts/generated_code.py` con los selectores capturados
5. Actualizar selectores en `src/core/scraper/auth.py` (líneas 27-34) y `downloader.py`

**IMPORTANTE:** Los selectores en `auth.py` marcados con TODO necesitan verificación:
- `SELECTOR_MENU_LOGGED` y `SELECTOR_LOGOUT` son placeholders

## Configuración

Archivo `.env`:
```env
SUNAT_RUC=20123456789
SUNAT_USER=usuario_sol
SUNAT_PASSWORD=clave_sol
DATA_DIR=./data
APP_DEBUG=false
```

URLs configuradas en `config.py`:
- Menu: `https://e-menu.sunat.gob.pe/cl-ti-itmenu/MenuInternet.htm`
- OAuth2: `https://api-seguridad.sunat.gob.pe/v1/clientessol/.../oauth2/loginMenuSol`

## Patrones de Código

### UI: Herencia de BaseDocumentView
Todas las vistas de documentos heredan de `BaseDocumentView` que provee:
- Filtros de fecha (date_desde, date_hasta)
- Campo de búsqueda
- Tabla con columnas estándar
- Barra de progreso
- Métodos `_on_descargar()` y `_on_filtrar()` para sobrescribir

### Async en Qt
El scraping async se ejecuta en QThread usando `asyncio.run()`:
```python
def run(self):
    asyncio.run(self._run_async())
```

### Organización de Archivos Descargados
El `DocumentClassifier` organiza en: `data/{ruc}/{tipo}/{direccion}/{año}/{mes}/`
