"""
Script para inspeccionar elementos de SUNAT en tiempo real.

Ejecutar:
    python scripts/inspector.py

Abre el navegador con las DevTools y el inspector de Playwright.
Útil para encontrar selectores específicos.
"""

import asyncio
from playwright.async_api import async_playwright


async def main():
    SUNAT_URL = "https://e-menu.sunat.gob.pe/cl-ti-itmenu/MenuInternet.htm"

    print("=" * 60)
    print("PLAYWRIGHT INSPECTOR - Inspección de SUNAT")
    print("=" * 60)
    print()
    print("Se abrirá:")
    print("1. Navegador con SUNAT")
    print("2. Inspector de Playwright (ventana separada)")
    print()
    print("En el inspector puedes:")
    print("- Hacer clic en elementos para ver su selector")
    print("- Probar selectores en tiempo real")
    print("- Ver el código generado")
    print()

    async with async_playwright() as p:
        # Lanzar con inspector habilitado
        browser = await p.chromium.launch(
            headless=False,
            devtools=True
        )

        context = await browser.new_context(
            viewport={"width": 1280, "height": 720}
        )

        page = await context.new_page()

        # Pausar para inspección manual
        await page.goto(SUNAT_URL)

        print()
        print("Navegador abierto. Inspecciona los elementos que necesites.")
        print("Presiona ENTER en esta terminal cuando termines...")
        print()

        input()

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
