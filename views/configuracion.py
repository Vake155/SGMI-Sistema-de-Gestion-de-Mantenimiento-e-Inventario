import os
import sys
import shutil
import tkinter as tk
from tkinter import filedialog
from datetime import datetime

from database import obtener_config, guardar_config, RUTA_DB
from ui_helpers import C, btn_accion
from views.dialogs import notificacion


def _validar_db(ruta):
    """Comprueba que el archivo sea un SQLite válido con las tablas esperadas."""
    import sqlite3
    tablas_requeridas = {"empresa", "inventario", "incidencias",
                         "mantenimientos_preventivos", "inventario_ae", "mantenimientos"}
    try:
        conn = sqlite3.connect(ruta)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tablas = {row[0] for row in cursor.fetchall()}
        conn.close()
        faltantes = tablas_requeridas - tablas
        if faltantes:
            return False, f"Faltan tablas: {', '.join(faltantes)}"
        return True, ""
    except Exception as e:
        return False, str(e)


def construir_configuracion(contenedor: tk.Frame, nav):
    contenedor.configure(bg=C.bg)

    limite_actual  = obtener_config("limite_stock")
    empresa_actual = obtener_config("empresa")

    # ─── HEADER ───────────────────────────────────────────────────────────────
    header = tk.Frame(contenedor, bg=C.primary, height=60)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="⚙️  CONFIGURACIÓN DEL SISTEMA",
             font=("Segoe UI", 15, "bold"), fg="white", bg=C.primary).pack(side="left", padx=24, pady=16)

    # ─── CUERPO ───────────────────────────────────────────────────────────────
    body = tk.Frame(contenedor, bg=C.bg)
    body.pack(fill="both", expand=True, padx=24, pady=20)

    def _card(titulo, icono):
        wrapper = tk.Frame(body, bg=C.bg)
        wrapper.pack(fill="x", pady=(0, 14))
        tk.Label(wrapper, text=f"{icono}  {titulo}", font=("Segoe UI", 8, "bold"),
                 fg=C.muted, bg=C.bg).pack(anchor="w", pady=(0, 4))
        card = tk.Frame(wrapper, bg=C.surface,
                        highlightbackground=C.border, highlightthickness=1)
        card.pack(fill="x")
        return card

    def _label(parent, texto):
        tk.Label(parent, text=texto, font=("Segoe UI", 8, "bold"),
                 fg=C.muted, bg=C.surface).pack(anchor="w", padx=20, pady=(14, 4))

    def _entry(parent, valor_inicial):
        fila = tk.Frame(parent, bg=C.surface)
        fila.pack(fill="x", padx=20, pady=(0, 16))
        e = tk.Entry(fila, font=("Segoe UI", 11), bg=C.input, fg=C.text,
                     relief="flat", bd=0, highlightthickness=1,
                     highlightbackground=C.border, highlightcolor=C.accent,
                     insertbackground=C.primary)
        e.pack(side="left", fill="x", expand=True, ipady=7)
        e.insert(0, valor_inicial)
        return e, fila

    def _btn(parent, texto, cmd, color, color_dark, side="right"):
        b = tk.Button(parent, text=texto, command=cmd,
                      font=("Segoe UI", 9, "bold"), bg=color, fg="white",
                      activebackground=color_dark, activeforeground="white",
                      relief="flat", cursor="hand2", padx=14, pady=6)
        b.pack(side=side, padx=(8, 0))
        b.bind("<Enter>", lambda e: b.config(bg=color_dark))
        b.bind("<Leave>", lambda e: b.config(bg=color))
        return b

    def _btn_guardar(parent, texto, cmd):
        return _btn(parent, texto, cmd, C.success, C.success_dark)

    # ── Límite de stock ───────────────────────────────────────────────────────
    card_stock = _card("LÍMITE DE STOCK CRÍTICO", "📦")
    _label(card_stock, "Cantidad mínima antes de alerta")
    entry_limite, fila_stock = _entry(card_stock, limite_actual)

    def guardar_limite():
        valor = entry_limite.get().strip()
        if valor.isdigit():
            guardar_config("limite_stock", valor)
            nav.recargar_limite_stock()
            notificacion(contenedor, "Nuevo límite guardado correctamente.\nRequiere reiniciar.", "Guardado", C.success)
        else:
            notificacion(contenedor, "Debe ser un número entero.", "Error", C.danger)
    _btn_guardar(fila_stock, "Guardar", guardar_limite)

    # ── Nombre empresa ────────────────────────────────────────────────────────
    card_emp = _card("NOMBRE DE LA EMPRESA", "🏢")
    _label(card_emp, "Nombre que aparece en el sistema")
    entry_empresa, fila_emp = _entry(card_emp, empresa_actual)

    def guardar_empresa():
        guardar_config("empresa", entry_empresa.get().strip())
        nav.recargar_empresa()
        notificacion(contenedor, "Nombre de empresa actualizado correctamente.\nRequiere reiniciar.", "Guardado", C.success)
    _btn_guardar(fila_emp, "Guardar", guardar_empresa)

    # ── Copia de seguridad ────────────────────────────────────────────────────
    card_db = _card("COPIA DE SEGURIDAD", "💾")

    _label(card_db, "Exportar base de data")
    fila_export = tk.Frame(card_db, bg=C.surface)
    fila_export.pack(fill="x", padx=20, pady=(0, 8))
    tk.Label(fila_export, text="Guarda una copia del archivo empresa.db en la ubicación que elijas.",
             font=("Segoe UI", 9), fg=C.muted, bg=C.surface).pack(side="left", fill="x", expand=True)

    def exportar_db():
        fecha   = datetime.now().strftime("%Y%m%d_%H%M%S")
        destino = filedialog.asksaveasfilename(
            parent=contenedor,
            title="Exportar copia de seguridad",
            defaultextension=".db",
            initialfile=f"empresa_backup_{fecha}.db",
            initialdir=os.path.join(os.path.dirname(RUTA_DB), "backups"),
            filetypes=[("Base de data SQLite", "*.db"), ("Todos los archivos", "*.*")]
        )
        if not destino:
            return
        os.makedirs(os.path.join(os.path.dirname(RUTA_DB), "backups"), exist_ok=True)
        try:
            shutil.copy2(RUTA_DB, destino)
            notificacion(contenedor, f"Copia exportada correctamente:\n{os.path.basename(destino)}", "Exportado", C.success)
        except Exception as ex:
            notificacion(contenedor, f"Error al exportar:\n{ex}", "Error", C.danger)
    _btn(fila_export, "⬆  Exportar", exportar_db, C.accent, C.primary)

    _label(card_db, "Importar base de data")
    fila_import = tk.Frame(card_db, bg=C.surface)
    fila_import.pack(fill="x", padx=20, pady=(0, 16))
    tk.Label(fila_import, text="Restaura un backup anterior. Se verificará el archivo antes de importar.",
             font=("Segoe UI", 9), fg=C.muted, bg=C.surface).pack(side="left", fill="x", expand=True)

    def importar_db():
        origen = filedialog.askopenfilename(
            parent=contenedor,
            title="Seleccionar copia de seguridad",
            filetypes=[("Base de data SQLite", "*.db"), ("Todos los archivos", "*.*")]
        )
        if not origen:
            return
        valido, motivo = _validar_db(origen)
        if not valido:
            notificacion(contenedor, f"El archivo seleccionado no es válido y no se importará.\n\n{motivo}",
                         "Archivo no válido", C.danger)
            return

        confirm = tk.Toplevel(contenedor)
        confirm.title("Confirmar importación")
        confirm.configure(bg=C.surface)
        confirm.resizable(False, False)
        confirm.grab_set()
        confirm.geometry("460x220")
        confirm.update_idletasks()
        root = contenedor.winfo_toplevel()
        x = root.winfo_x() + (root.winfo_width()  - 460) // 2
        y = root.winfo_y() + (root.winfo_height() - 220) // 2
        confirm.geometry(f"+{x}+{y}")

        tk.Label(confirm, text="⚠️  ¿Estás seguro?",
                 font=("Segoe UI", 12, "bold"), fg=C.danger, bg=C.surface).pack(pady=(18, 4))
        tk.Label(confirm, text="Se sobreescribirá la base de data actual.\nEsta acción no se puede deshacer.",
                 font=("Segoe UI", 9), fg=C.muted, bg=C.surface, justify="center").pack()

        hacer_backup = tk.BooleanVar(value=True)
        tk.Checkbutton(confirm, text="Hacer copia de seguridad del archivo actual antes de importar",
                       variable=hacer_backup, font=("Segoe UI", 9), fg=C.text, bg=C.surface,
                       activebackground=C.surface, selectcolor=C.input, cursor="hand2").pack(pady=(10, 0))

        btns = tk.Frame(confirm, bg=C.surface)
        btns.pack(pady=14)

        def confirmar():
            confirm.destroy()
            try:
                if hacer_backup.get():
                    fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
                    carpeta = os.path.join(os.path.dirname(RUTA_DB), "backups")
                    os.makedirs(carpeta, exist_ok=True)
                    shutil.copy2(RUTA_DB, os.path.join(carpeta, f"empresa_antes_import_{fecha}.db"))
                shutil.copy2(origen, RUTA_DB)
                notificacion(contenedor, "Base de data importada correctamente.\nLa aplicación se cerrará.", "Importado", C.success)
                contenedor.after(1500, sys.exit)
            except Exception as ex:
                notificacion(contenedor, f"Error al importar:\n{ex}", "Error", C.danger)

        tk.Button(btns, text="Cancelar", command=confirm.destroy,
                  font=("Segoe UI", 9), bg=C.grey_btn, fg="white",
                  relief="flat", cursor="hand2", padx=12, pady=5).pack(side="left", padx=6)
        tk.Button(btns, text="Sí, importar", command=confirmar,
                  font=("Segoe UI", 9, "bold"), bg=C.danger, fg="white",
                  activebackground="#c0392b", relief="flat", cursor="hand2",
                  padx=12, pady=5).pack(side="left", padx=6)

    _btn(fila_import, "⬇  Importar", importar_db, C.danger, "#c0392b")

    # ── Eliminar todos los data ──────────────────────────────────────────────
    card_del = _card("ELIMINAR TODOS LOS DATOS", "🗑️")
    _label(card_del, "Borrar base de data del sistema")
    fila_del = tk.Frame(card_del, bg=C.surface)
    fila_del.pack(fill="x", padx=20, pady=(0, 16))
    tk.Label(fila_del, text="Elimina permanentemente el archivo empresa.db. Esta acción es irreversible.",
             font=("Segoe UI", 9), fg=C.muted, bg=C.surface).pack(side="left", fill="x", expand=True)

    def eliminar_todos_los_datos():
        confirm_del = tk.Toplevel(contenedor)
        confirm_del.title("Eliminar todos los data")
        confirm_del.configure(bg=C.surface)
        confirm_del.resizable(False, False)
        confirm_del.grab_set()
        confirm_del.geometry("460x240")
        confirm_del.update_idletasks()
        root = contenedor.winfo_toplevel()
        x = root.winfo_x() + (root.winfo_width()  - 460) // 2
        y = root.winfo_y() + (root.winfo_height() - 240) // 2
        confirm_del.geometry(f"+{x}+{y}")

        tk.Label(confirm_del, text="⚠️  ¿Eliminar todos los data?",
                 font=("Segoe UI", 12, "bold"), fg=C.danger, bg=C.surface).pack(pady=(18, 4))
        tk.Label(confirm_del,
                 text="Se eliminará el archivo empresa.db de la carpeta data.\n"
                      "Todos los data se perderán de forma permanente.\nEsta acción NO se puede deshacer.",
                 font=("Segoe UI", 9), fg=C.muted, bg=C.surface, justify="center").pack()

        hacer_backup_del = tk.BooleanVar(value=True)
        tk.Checkbutton(confirm_del, text="Hacer copia de seguridad antes de eliminar",
                       variable=hacer_backup_del, font=("Segoe UI", 9), fg=C.text, bg=C.surface,
                       activebackground=C.surface, selectcolor=C.input, cursor="hand2").pack(pady=(10, 0))

        btns_del = tk.Frame(confirm_del, bg=C.surface)
        btns_del.pack(pady=14)

        def confirmar_eliminacion():
            confirm_del.destroy()
            try:
                if hacer_backup_del.get():
                    fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
                    carpeta = os.path.join(os.path.dirname(RUTA_DB), "backups")
                    os.makedirs(carpeta, exist_ok=True)
                    shutil.copy2(RUTA_DB, os.path.join(carpeta, f"empresa_antes_eliminar_{fecha}.db"))
                import sqlite3, gc
                gc.collect()
                try:
                    conn_tmp = sqlite3.connect(RUTA_DB)
                    conn_tmp.close()
                except sqlite3.Error:
                    pass
                ruta_tmp = RUTA_DB + ".eliminando"
                os.rename(RUTA_DB, ruta_tmp)
                try:
                    os.remove(ruta_tmp)
                except sqlite3.Error:
                    pass
                notificacion(contenedor, "Base de data eliminada correctamente.\nLa aplicación se cerrará.", "Eliminado", C.success)
                contenedor.after(1500, sys.exit)
            except FileNotFoundError:
                notificacion(contenedor, "El archivo empresa.db no fue encontrado.", "Error", C.danger)
            except Exception as ex:
                notificacion(contenedor, f"Error al eliminar:\n{ex}", "Error", C.danger)

        tk.Button(btns_del, text="Cancelar", command=confirm_del.destroy,
                  font=("Segoe UI", 9), bg=C.grey_btn, fg="white",
                  relief="flat", cursor="hand2", padx=12, pady=5).pack(side="left", padx=6)
        tk.Button(btns_del, text="Sí, eliminar todo", command=confirmar_eliminacion,
                  font=("Segoe UI", 9, "bold"), bg=C.danger, fg="white",
                  activebackground="#c0392b", relief="flat", cursor="hand2",
                  padx=12, pady=5).pack(side="left", padx=6)

    _btn(fila_del, "🗑  Eliminar data", eliminar_todos_los_datos, C.danger, "#c0392b")

    # ─── FOOTER ───────────────────────────────────────────────────────────────
    footer = tk.Frame(contenedor, bg=C.bg)
    footer.pack(fill="x", padx=24, pady=(0, 16))
    btn_accion(footer, "←  Cerrar", lambda: nav.ir_a("menu"), C.muted, C.grey_btn)
