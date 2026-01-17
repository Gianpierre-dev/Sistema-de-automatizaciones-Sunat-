"""
Script para capturar selectores de SUNAT usando Playwright Codegen.

Ejecutar:
    python scripts/codegen.py

Esto abrirá un navegador. Navega por SUNAT manualmente y Playwright
generará el código Python automáticamente.

El código generado se guardará en: scripts/generated_code.py
"""

import subprocess
import sys


def main():
    # URL del login SUNAT (OAuth2)
    SUNAT_URL = "https://e-menu.sunat.gob.pe/cl-ti-itmenu/MenuInternet.htm"
    # Este redirige automáticamente a:
    # https://api-seguridad.sunat.gob.pe/v1/clientessol/.../oauth2/loginMenuSol

    # Archivo donde se guardará el código generado
    OUTPUT_FILE = "scripts/generated_code.py"

    print("=" * 60)
    print("PLAYWRIGHT CODEGEN - Captura de selectores SUNAT")
    print("=" * 60)
    print()
    print("Instrucciones:")
    print("1. Se abrirá un navegador con el portal de SUNAT")
    print("2. Navega manualmente por el portal")
    print("3. Playwright generará el código automáticamente")
    print("4. Cuando termines, cierra el navegador")
    print(f"5. El código se guardará en: {OUTPUT_FILE}")
    print()
    print("Tip: Haz todas las acciones que necesitas automatizar:")
    print("   - Login con Clave SOL")
    print("   - Navegar a Consulta de Facturas")
    print("   - Seleccionar filtros")
    print("   - Descargar un documento de ejemplo")
    print()
    input("Presiona ENTER para iniciar...")

    # Ejecutar codegen
    cmd = [
        sys.executable, "-m", "playwright", "codegen",
        "--target", "python-async",
        "--output", OUTPUT_FILE,
        SUNAT_URL
    ]

    try:
        subprocess.run(cmd, check=True)
        print()
        print(f"Código guardado en: {OUTPUT_FILE}")
        print("Ahora copia los selectores al scraper.")
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
    except FileNotFoundError:
        print("Error: Playwright no está instalado.")
        print("Ejecuta: pip install playwright && playwright install chromium")


if __name__ == "__main__":
    main()
