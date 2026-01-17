@echo off
echo ========================================
echo PLAYWRIGHT CODEGEN - SUNAT
echo ========================================
echo.
echo Asegurate de tener el entorno virtual activado.
echo.
cd /d "%~dp0.."
python scripts/codegen.py
pause
