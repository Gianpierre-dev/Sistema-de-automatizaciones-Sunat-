from playwright.async_api import async_playwright, Browser, Page, BrowserContext
from typing import Optional
import asyncio


class SunatBrowser:
    """Maneja el navegador para automatización de SUNAT."""

    def __init__(self):
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None

    async def start(self, headless: bool = True) -> Page:
        """Inicia el navegador y retorna la página."""
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=headless,
            args=["--disable-blink-features=AutomationControlled"]
        )
        self._context = await self._browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        self._page = await self._context.new_page()
        return self._page

    async def close(self):
        """Cierra el navegador y libera recursos."""
        if self._page:
            await self._page.close()
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    @property
    def page(self) -> Optional[Page]:
        return self._page

    async def screenshot(self, path: str):
        """Toma una captura de pantalla."""
        if self._page:
            await self._page.screenshot(path=path)

    async def wait_for_navigation(self, timeout: int = 30000):
        """Espera a que la página navegue."""
        if self._page:
            await self._page.wait_for_load_state("networkidle", timeout=timeout)
