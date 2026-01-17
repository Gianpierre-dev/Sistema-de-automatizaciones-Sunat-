# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Descripción del Proyecto

Sistema de automatización para la gestión de documentos tributarios electrónicos de **SUNAT** (Superintendencia Nacional de Aduanas y de Administración Tributaria). Aplicación de escritorio con PySide6 que descarga, organiza y gestiona facturas electrónicas siguiendo el estándar UBL 2.1.

## Stack Tecnológico

| Componente | Tecnología |
|------------|------------|
| UI | PySide6 + Qt Material |
| Scraping | Playwright (async) |
| Base de datos | SQLite + SQLAlchemy |
| Parser XML | lxml (UBL 2.1) |
| Configuración | python-dotenv + pydantic |
| Empaquetado | PyInstaller |

## Setup Rápido

```bash
# Opción 1: Ejecutar setup automático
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

# Inspeccionar elementos de SUNAT
python scripts/inspector.py

# Probar login con credenciales de .env
python scripts/test_login.py

# Capturar screenshots del flujo
python scripts/capture_flow.py

# Empaquetar como .exe
pyinstaller --onefile --windowed --name="SUNAT-Automatizador" main.py
```

## Scripts de Desarrollo

| Script | Descripción |
|--------|-------------|
| `scripts/codegen.py` | Abre SUNAT, navegas manualmente, genera código Python con selectores |
| `scripts/inspector.py` | Abre navegador con DevTools para inspeccionar elementos |
| `scripts/test_login.py` | Prueba el login con las credenciales del .env |
| `scripts/capture_flow.py` | Toma screenshots y guarda HTML de cada página |

## Arquitectura del Proyecto

```
src/
├── ui/                     # Interfaz gráfica PySide6
│   ├── main_window.py      # Ventana principal
│   ├── components/         # Widgets reutilizables (sidebar, etc.)
│   └── views/              # Vistas de cada módulo
├── core/
│   ├── scraper/            # Automatización SUNAT
│   │   ├── browser.py      # Manejo de Playwright
│   │   ├── auth.py         # Login con Clave SOL
│   │   └── downloader.py   # Descarga de documentos
│   ├── parser/
│   │   └── ubl.py          # Parser XML UBL 2.1
│   └── organizer/
│       └── classifier.py   # Clasificación de documentos
├── data/
│   ├── models.py           # Modelos SQLAlchemy
│   └── database.py         # Conexión a BD
├── workers/
│   └── scraper_worker.py   # QThread para scraping async
└── config.py               # Configuración (pydantic-settings)
scripts/
├── codegen.py              # Generador de código Playwright
├── inspector.py            # Inspector de elementos
├── test_login.py           # Test de autenticación
├── capture_flow.py         # Captura de flujo con screenshots
└── generated_code.py       # Código generado por codegen (gitignore)
```

## Módulos del Sistema

| Módulo | Tipo | Dirección |
|--------|------|-----------|
| 1 | Facturas | Emitidas (incluye NC, ND, Rechazadas) |
| 2 | Facturas | Recibidas |
| 3 | Boletas | Emitidas |
| 4 | Boletas | Recibidas |
| 5 | Guías de Remisión | Emitidas |
| 6 | Guías de Remisión | Recibidas |
| 7 | Guías de Transportista | Emitidas |
| 8 | Guías de Transportista | Recibidas |

**Subtipos:** NC = Nota de Crédito, ND = Nota de Débito

## Flujo de Desarrollo de Selectores

1. Ejecutar `python scripts/codegen.py`
2. Navegar por SUNAT manualmente (login, consultas, descargas)
3. Cerrar el navegador
4. Revisar `scripts/generated_code.py` con los selectores capturados
5. Copiar los selectores a `src/core/scraper/auth.py` y `downloader.py`

## Configuración

Crear archivo `.env` basado en `.env.example`:

```env
SUNAT_RUC=20123456789
SUNAT_USER=usuario_sol
SUNAT_PASSWORD=clave_sol
DATA_DIR=./data
```

## Patrones de Código

- **UI**: Patrón MVP (Model-View-Presenter)
- **Scraping**: Async con Playwright, ejecutado en QThread
- **Base de datos**: Repository pattern con SQLAlchemy
- **Señales Qt**: Comunicación entre worker y UI mediante Signal/Slot
