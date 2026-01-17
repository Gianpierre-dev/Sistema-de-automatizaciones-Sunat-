@echo off
echo ========================================
echo SETUP - SUNAT Automatizador
echo ========================================
echo.

echo [1/4] Creando entorno virtual...
python -m venv venv
call venv\Scripts\activate

echo.
echo [2/4] Instalando dependencias...
pip install -r requirements.txt

echo.
echo [3/4] Instalando navegador Chromium...
playwright install chromium

echo.
echo [4/4] Creando archivo .env...
if not exist .env (
    copy .env.example .env
    echo Archivo .env creado. Editalo con tus credenciales SUNAT.
) else (
    echo Archivo .env ya existe.
)

echo.
echo ========================================
echo SETUP COMPLETADO
echo ========================================
echo.
echo Siguiente paso:
echo 1. Edita el archivo .env con tus credenciales SUNAT
echo 2. Ejecuta: python scripts/codegen.py
echo 3. Navega por SUNAT para capturar los selectores
echo.
pause
