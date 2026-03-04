from database import inicializar_db, cargar_datos, guardar_datos
from database import obtener_limite_stock, crear_tabla_configuracion, obtener_config, backup_automatico_arranque
from models import Empresa
from ui_helpers import RUTA_LOGO
from views.inicio import inicio
from navigation import NavigationManager
import tkinter as tk


def main():
    # ── Inicialización de BD ──────────────────────────────────────────────────
    inicializar_db()
    backup_automatico_arranque()   # ← copia de seguridad automática al arrancar
    empresa = cargar_datos()

    # ── Primera ejecución: pedir nombre de empresa ────────────────────────────
    if empresa is None:
        nombre_empresa = inicio()
        if not nombre_empresa:
            return
        empresa = Empresa(nombre_empresa)
        guardar_datos(empresa)

    crear_tabla_configuracion(empresa)
    limite_stock = obtener_limite_stock()
    empresa.nombre_empresa = obtener_config("empresa")

    # ── Ventana raíz única ────────────────────────────────────────────────────
    root = tk.Tk()
    root.after(150, lambda: root.iconbitmap(RUTA_LOGO))
    root.title("SGMI — Sistema de Gestión de Mantenimiento Industrial")
    root.configure(bg="#F4F6F9")
    root.attributes("-fullscreen", True)

    # ── Navegación centralizada ───────────────────────────────────────────────
    nav = NavigationManager(root, empresa, limite_stock)
    nav.ir_a("alertas", push_historial=False)

    root.mainloop()


if __name__ == "__main__":
    main()
