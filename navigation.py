"""
navigation.py — Gestor centralizado de navegación para SGMI.

Toda la app vive en UNA sola ventana (root).
Las vistas se construyen dentro de un frame contenedor que se
destruye y reemplaza limpiamente en cada transición, sin acumular
Toplevel ni memory leaks.

Uso:
    nav = NavigationManager(root, empresa, limite_stock)
    nav.ir_a("alertas")          # primera pantalla
    nav.ir_a("menu")
    nav.ir_a("inventario")
    nav.ir_a("mantenimiento")
    nav.ir_a("incidencias")
    nav.ir_a("reportes")
    nav.ir_a("configuracion")
    nav.ir_a("mantenimiento_preventivo")
    nav.ir_a("mantenimiento_correctivo")
    nav.ir_a("activos")
    nav.ir_a("historial")

Cada vista recibe (contenedor, nav) y construye sus widgets
dentro de `contenedor`.  Cuando quiere navegar llama a nav.ir_a().
"""

import tkinter as tk

class NavigationManager:
    def __init__(self, root: tk.Tk, empresa, limite_stock: int):
        self.root         = root
        self.empresa      = empresa
        self.limite_stock = limite_stock

        self._historial: list[str] = []   # pila de rutas para "volver"
        self._frame_actual: tk.Frame | None = None

        # El contenedor ocupa toda la ventana root
        self._contenedor = tk.Frame(root, bg="#F4F6F9")
        self._contenedor.pack(fill="both", expand=True)

    # ── API pública ───────────────────────────────────────────────────────────

    def ir_a(self, destino: str, *, push_historial: bool = True):
        """Navega a la vista `destino`, destruyendo la actual."""
        self._limpiar()

        frame = tk.Frame(self._contenedor, bg="#F4F6F9")
        frame.pack(fill="both", expand=True)
        self._frame_actual = frame

        if push_historial and destino != "alertas":
            self._historial.append(destino)

        # Construir la vista correspondiente
        constructor = self._rutas().get(destino)
        if constructor is None:
            raise ValueError(f"Ruta desconocida: '{destino}'")
        constructor(frame)

    def volver(self):
        """Vuelve a la pantalla anterior en el historial."""
        if len(self._historial) > 1:
            self._historial.pop()          # quitar actual
            destino = self._historial[-1]
            self._historial.pop()          # ir_a lo volverá a añadir
            self.ir_a(destino)
        else:
            self.ir_a("menu")

    def recargar_limite_stock(self):
        """Llama a esto desde Configuración cuando cambia el límite."""
        from database import obtener_limite_stock
        self.limite_stock = obtener_limite_stock()

    def recargar_empresa(self):
        """Llama a esto desde Configuración cuando cambia el nombre."""
        from database import obtener_config
        nombre = obtener_config("empresa")
        if nombre:
            self.empresa.nombre_empresa = nombre

    # ── Registro de rutas ─────────────────────────────────────────────────────

    def _rutas(self) -> dict:
        # Import local para evitar ciclos
        from views.alertas        import construir_alertas
        from views.menu_principal import construir_menu
        from views.inventario     import construir_inventario
        from views.mantenimiento  import construir_mantenimiento
        from views.incidencias    import construir_incidencias
        from views.reportes       import construir_reporte
        from views.configuracion  import construir_configuracion
        from views.activos        import construir_activos
        from views.preventivo     import construir_preventivo
        from views.correctivo     import construir_correctivo
        from views.historial      import construir_historial

        return {
            "alertas":                   lambda f: construir_alertas(f, self),
            "menu":                      lambda f: construir_menu(f, self),
            "inventario":                lambda f: construir_inventario(f, self),
            "mantenimiento":             lambda f: construir_mantenimiento(f, self),
            "incidencias":               lambda f: construir_incidencias(f, self),
            "reportes":                  lambda f: construir_reporte(f, self),
            "configuracion":             lambda f: construir_configuracion(f, self),
            "activos":                   lambda f: construir_activos(f, self),
            "mantenimiento_preventivo":  lambda f: construir_preventivo(f, self),
            "mantenimiento_correctivo":  lambda f: construir_correctivo(f, self),
            "historial":                 lambda f: construir_historial(f, self),
        }

    # ── Privado ───────────────────────────────────────────────────────────────

    def _limpiar(self):
        """Destruye el frame actual y libera todos sus widgets."""
        if self._frame_actual and self._frame_actual.winfo_exists():
            self._frame_actual.destroy()
        self._frame_actual = None
