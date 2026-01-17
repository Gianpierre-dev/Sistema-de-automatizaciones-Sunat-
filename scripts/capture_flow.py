"""
Script para capturar el flujo completo de SUNAT con screenshots.

Ejecutar:
    python scripts/capture_flow.py

Navega manualmente por SUNAT y el script tomará screenshots
de cada página para documentar el flujo.
"""

import asyncio
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright


async def main():
    SUNAT_URL = "https://e-menu.sunat.gob.pe/cl-ti-itmenu/MenuInternet.htm"

    # Crear carpeta para screenshots
    screenshots_dir = Path("scripts/screenshots")
    screenshots_dir.mkdir(exist_ok=True)

    print("=" * 60)
    print("CAPTURA DE FLUJO SUNAT")
    print("=" * 60)
    print()
    print(f"Screenshots se guardarán en: {screenshots_dir}")
    print()
    print("Comandos disponibles:")
    print("  s  - Tomar screenshot")
    print("  i  - Mostrar info de la página actual")
    print("  q  - Salir")
    print()

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(viewport={"width": 1366, "height": 768})
        page = await context.new_page()

        await page.goto(SUNAT_URL)

        screenshot_count = 0

        while True:
            cmd = input("\nComando (s=screenshot, i=info, q=salir): ").strip().lower()

            if cmd == "q":
                break

            elif cmd == "s":
                screenshot_count += 1
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = screenshots_dir / f"{screenshot_count:02d}_{timestamp}.png"
                await page.screenshot(path=str(filename), full_page=True)
                print(f"Screenshot guardado: {filename}")

                # También guardar el HTML
                html_filename = screenshots_dir / f"{screenshot_count:02d}_{timestamp}.html"
                html_content = await page.content()
                with open(html_filename, "w", encoding="utf-8") as f:
                    f.write(html_content)
                print(f"HTML guardado: {html_filename}")

            elif cmd == "i":
                print(f"URL: {page.url}")
                print(f"Título: {await page.title()}")

                # Mostrar algunos elementos importantes
                forms = await page.query_selector_all("form")
                buttons = await page.query_selector_all("button, input[type='submit']")
                inputs = await page.query_selector_all("input[type='text'], input[type='password']")

                print(f"Formularios: {len(forms)}")
                print(f"Botones: {len(buttons)}")
                print(f"Campos de texto: {len(inputs)}")

        await browser.close()

    print()
    print(f"Total screenshots: {screenshot_count}")
    print(f"Guardados en: {screenshots_dir}")


if __name__ == "__main__":
    asyncio.run(main())
