from playwright.async_api import Page
from src.config import settings
import asyncio


class SunatAuth:
    """
    Maneja la autenticación con SUNAT usando Clave SOL.

    El flujo de login es:
    1. Navegar a https://e-menu.sunat.gob.pe/cl-ti-itmenu/MenuInternet.htm
    2. Redirige a https://api-seguridad.sunat.gob.pe/.../oauth2/loginMenuSol
    3. Ingresar RUC, Usuario y Contraseña
    4. Submit del formulario
    5. Redirige de vuelta al menú de SUNAT

    IMPORTANTE: Los selectores marcados con TODO deben actualizarse
    usando el script: python scripts/codegen.py
    """

    # URL inicial (redirige al OAuth2)
    MENU_URL = "https://e-menu.sunat.gob.pe/cl-ti-itmenu/MenuInternet.htm"

    # ============================================================
    # SELECTORES LOGIN SUNAT
    # ============================================================
    SELECTOR_RUC = '#txtRuc'
    SELECTOR_USUARIO = '#txtUsuario'
    SELECTOR_PASSWORD = '#txtContrasena'
    SELECTOR_SUBMIT = '#btnAceptar'

    # Elementos post-login (para verificar éxito)
    SELECTOR_MENU_LOGGED = '.menu-usuario'          # TODO: Actualizar cuando tengas el selector
    SELECTOR_LOGOUT = 'a[href*="logout"]'           # TODO: Actualizar cuando tengas el selector
    # ============================================================

    def __init__(self, page: Page):
        self.page = page
        self._is_logged_in = False

    async def login(self, ruc: str = None, usuario: str = None, password: str = None) -> bool:
        """
        Realiza el login en SUNAT con Clave SOL.

        Args:
            ruc: RUC de la empresa (usa config si no se proporciona)
            usuario: Usuario SOL (usa config si no se proporciona)
            password: Contraseña SOL (usa config si no se proporciona)

        Returns:
            bool: True si el login fue exitoso
        """
        ruc = ruc or settings.sunat_ruc
        usuario = usuario or settings.sunat_user
        password = password or settings.sunat_password

        if not all([ruc, usuario, password]):
            raise ValueError("Faltan credenciales de SUNAT")

        try:
            # 1. Navegar al menú (redirige automáticamente al login OAuth2)
            print(f"Navegando a {self.MENU_URL}...")
            await self.page.goto(self.MENU_URL)

            # Esperar a que cargue el formulario de login
            await self.page.wait_for_load_state("networkidle")

            # 2. Esperar que aparezca el campo de RUC
            print("Esperando formulario de login...")
            await self.page.wait_for_selector(self.SELECTOR_RUC, timeout=15000)

            # 3. Ingresar credenciales
            print("Ingresando RUC...")
            await self.page.fill(self.SELECTOR_RUC, ruc)

            print("Ingresando usuario...")
            await self.page.fill(self.SELECTOR_USUARIO, usuario)

            print("Ingresando contraseña...")
            await self.page.fill(self.SELECTOR_PASSWORD, password)

            # 4. Click en botón de login
            print("Enviando formulario...")
            await self.page.click(self.SELECTOR_SUBMIT)

            # 5. Esperar redirección post-login
            await self.page.wait_for_load_state("networkidle", timeout=30000)

            # 6. Verificar si el login fue exitoso
            self._is_logged_in = await self._verify_login()

            if self._is_logged_in:
                print("Login exitoso!")
            else:
                print("Login fallido - verificar credenciales o selectores")

            return self._is_logged_in

        except Exception as e:
            print(f"Error en login: {e}")
            # Tomar screenshot para debug
            await self.page.screenshot(path="error_login.png")
            return False

    async def _verify_login(self) -> bool:
        """Verifica si el login fue exitoso."""
        try:
            # Verificar URL (si redirigió al menú)
            current_url = self.page.url
            print(f"URL actual: {current_url}")

            # Verificar si estamos en el menú (no en el login)
            if "api-seguridad" in current_url or "loginMenuSol" in current_url:
                # Todavía estamos en el login - falló
                return False

            # Buscar elementos que indican sesión activa
            menu_element = await self.page.query_selector(self.SELECTOR_MENU_LOGGED)

            return menu_element is not None or "menu" in current_url.lower()

        except Exception as e:
            print(f"Error verificando login: {e}")
            return False

    async def logout(self):
        """Cierra la sesión en SUNAT."""
        try:
            logout_btn = await self.page.query_selector(self.SELECTOR_LOGOUT)
            if logout_btn:
                await logout_btn.click()
                await self.page.wait_for_load_state("networkidle")
            self._is_logged_in = False
        except Exception as e:
            print(f"Error en logout: {e}")

    @property
    def is_logged_in(self) -> bool:
        return self._is_logged_in
