"""
Script para probar el login de SUNAT.

Ejecutar:
    python scripts/test_login.py

Pide las credenciales por consola y prueba el login.
"""

import asyncio
import sys
import os
import getpass

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from playwright.async_api import async_playwright


async def main():
    print("=" * 60)
    print("TEST LOGIN SUNAT")
    print("=" * 60)
    print()

    # Pedir credenciales por consola
    ruc = input("RUC: ").strip()
    usuario = input("Usuario SOL: ").strip()
    password = getpass.getpass("Contraseña SOL: ")

    if not all([ruc, usuario, password]):
        print("Error: Debes ingresar RUC, usuario y contraseña")
        return

    print()
    print(f"RUC: {ruc}")
    print(f"Usuario: {usuario}")
    print(f"Password: {'*' * len(password)}")
    print()

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(viewport={"width": 1280, "height": 720})
        page = await context.new_page()

        try:
            # ============================================================
            # SELECTORES LOGIN SUNAT
            # ============================================================
            SELECTOR_RUC = '#txtRuc'
            SELECTOR_USUARIO = '#txtUsuario'
            SELECTOR_PASSWORD = '#txtContrasena'
            SELECTOR_SUBMIT = '#btnAceptar'
            # ============================================================

            print("1. Navegando a SUNAT...")
            await page.goto("https://e-menu.sunat.gob.pe/cl-ti-itmenu/MenuInternet.htm")
            await page.wait_for_load_state("networkidle")

            print(f"   URL actual: {page.url}")

            print("2. Esperando formulario de login...")
            await page.wait_for_selector(SELECTOR_RUC, timeout=15000)

            print("3. Ingresando RUC...")
            await page.fill(SELECTOR_RUC, ruc)

            print("4. Ingresando usuario...")
            await page.fill(SELECTOR_USUARIO, usuario)

            print("5. Ingresando contraseña...")
            await page.fill(SELECTOR_PASSWORD, password)

            print("6. Haciendo clic en Ingresar...")
            await page.click(SELECTOR_SUBMIT)

            print("7. Esperando respuesta...")
            await page.wait_for_load_state("networkidle", timeout=30000)

            current_url = page.url
            print(f"URL actual: {current_url}")

            # Verificar resultado
            if "api-seguridad" in current_url or "loginMenuSol" in current_url:
                print("❌ Login fallido - aún en página de login")
            else:
                print("✓ Posible login exitoso - redirigido al menú")

            print()
            print("Revisa el navegador para ver si el login fue exitoso.")
            print("Presiona ENTER para cerrar...")
            input()

        except Exception as e:
            print(f"Error: {e}")
            print()
            print("Presiona ENTER para cerrar...")
            input()

        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
