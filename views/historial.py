import tkinter as tk
from tkinter import ttk
from datetime import datetime
from database import obtener_lista_activos_simple, obtener_historial_correctivo
from generador import generar_pdf_historial_activo
from ui_helpers import C, btn_accion, RUTA_LOGO
from views.dialogs import notificacion


def construir_historial(contenedor: tk.Frame, nav):
    contenedor.configure(bg=C.bg)

    header = tk.Frame(contenedor, bg=C.primary, height=60)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="📋  HISTORIAL DE MANTENIMIENTOS CORRECTIVOS",
             font=("Segoe UI", 15, "bold"), fg="white", bg=C.primary).pack(side="left", padx=24, pady=16)
    tk.Label(header, text=f"📅  {datetime.now().strftime('%d/%m/%Y')}",
             font=("Segoe UI", 9), fg="#7BAFD4", bg=C.primary).pack(side="right", padx=24)

    toolbar = tk.Frame(contenedor, bg=C.surface,
                       highlightbackground=C.border, highlightthickness=1, height=52)
    toolbar.pack(fill="x")
    toolbar.pack_propagate(False)
    tk.Label(toolbar, text="🔩  Activo:", font=("Segoe UI", 9, "bold"),
             fg=C.muted, bg=C.surface).pack(side="left", padx=(20, 6), pady=14)

    activos_raw  = obtener_lista_activos_simple()
    activos_dict = {}
    lista_activos = []
    for a in activos_raw:
        texto = f"{a[1]}"
        lista_activos.append(texto)
        activos_dict[texto] = a[0]

    combo_activo = ttk.Combobox(toolbar, values=lista_activos, state="readonly",
                                font=("Segoe UI", 10), width=46)
    combo_activo.pack(side="left", ipady=4, pady=10)

    lbl_contador = tk.Label(toolbar, text="", font=("Segoe UI", 8), fg=C.muted, bg=C.surface)
    lbl_contador.pack(side="right", padx=20)

    frame_tabla = tk.Frame(contenedor, bg=C.bg)
    frame_tabla.pack(fill="both", expand=True, padx=20, pady=(12, 0))

    columnas = ("Inicio", "Fin", "Descripción", "Productos")
    style = ttk.Style()
    style.theme_use("default")
    style.configure("HIS.Treeview", background=C.surface, fieldbackground=C.surface,
                    rowheight=30, font=("Segoe UI", 9))
    style.configure("HIS.Treeview.Heading", background=C.primary, foreground="white",
                    font=("Segoe UI", 9, "bold"), relief="flat")
    style.map("HIS.Treeview.Heading", background=[("active", C.primary_dark)])
    style.map("HIS.Treeview",         background=[("selected", "#D6E8F7")])

    tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=17, style="HIS.Treeview")
    tree.heading("Inicio",      text="Fecha Inicio")
    tree.heading("Fin",         text="Fecha Fin")
    tree.heading("Descripción", text="Descripción")
    tree.heading("Productos",   text="Productos Utilizados")
    tree.column("Inicio",      width=120, anchor="center")
    tree.column("Fin",         width=120, anchor="center")
    tree.column("Descripción", width=440, anchor="w")
    tree.column("Productos",   width=340, anchor="w")
    tree.pack(side="left", fill="both", expand=True)

    scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    def cargar_historial(event=None):
        tree.delete(*tree.get_children())
        seleccionado = combo_activo.get()
        if not seleccionado:
            return
        id_activo = activos_dict[seleccionado]
        datos = obtener_historial_correctivo(id_activo)
        for fila in datos:
            tree.insert("", "end", values=fila)
        n = len(datos)
        lbl_contador.config(text=f"{n} registro{'s' if n != 1 else ''} encontrado{'s' if n != 1 else ''}")

    combo_activo.bind("<<ComboboxSelected>>", cargar_historial)

    def ver_detalle(event):
        sel = tree.selection()
        if not sel:
            return
        valores = tree.item(sel)["values"]
        det = tk.Toplevel(contenedor)
        det.title("Detalle del Mantenimiento")
        det.iconbitmap(RUTA_LOGO)
        det.geometry("620x480")
        det.resizable(False, False)
        det.configure(bg=C.bg)
        det.grab_set()
        det.transient(contenedor.winfo_toplevel())

        hdr = tk.Frame(det, bg=C.primary, height=60)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="📋  Detalle del Mantenimiento", font=("Segoe UI", 12, "bold"),
                 fg="white", bg=C.primary).pack(side="left", padx=20, pady=16)

        card = tk.Frame(det, bg=C.surface, highlightbackground=C.border, highlightthickness=1)
        card.pack(fill="both", expand=True, padx=20, pady=14)
        body = tk.Frame(card, bg=C.surface)
        body.pack(fill="both", expand=True, padx=24, pady=16)

        def _fila_det(label, valor, es_texto=False):
            tk.Label(body, text=label, font=("Segoe UI", 8, "bold"),
                     fg=C.muted, bg=C.surface).pack(anchor="w", pady=(8, 2))
            if es_texto:
                t = tk.Text(body, height=6, font=("Segoe UI", 10),
                            bg=C.input, fg=C.text, relief="flat", bd=0,
                            highlightthickness=1, highlightbackground=C.border, wrap="word")
                t.pack(fill="x")
                t.insert("1.0", valor)
                t.config(state="disabled")
            else:
                tk.Label(body, text=valor, font=("Segoe UI", 10),
                         fg=C.text, bg=C.surface, anchor="w").pack(fill="x")

        _fila_det("FECHA INICIO",         valores[0])
        _fila_det("FECHA FIN",            valores[1])
        _fila_det("DESCRIPCIÓN",          valores[2], es_texto=True)
        _fila_det("PRODUCTOS UTILIZADOS", valores[3] or "—")

        footer_det = tk.Frame(card, bg=C.surface)
        footer_det.pack(fill="x", padx=24, pady=(0, 16))
        b = tk.Button(footer_det, text="Cerrar", command=det.destroy,
                      font=("Segoe UI", 10, "bold"), bg=C.muted, fg="white",
                      activebackground="#4B5563", relief="flat", cursor="hand2", padx=18, pady=8)
        b.pack(side="right")
        b.bind("<Enter>", lambda e: b.config(bg="#4B5563"))
        b.bind("<Leave>", lambda e: b.config(bg=C.muted))

    tree.bind("<Double-1>", ver_detalle)

    footer = tk.Frame(contenedor, bg=C.bg)
    footer.pack(fill="x", padx=20, pady=12)
    tk.Label(footer, text="💡 Doble clic en una fila para ver el detalle completo",
             font=("Segoe UI", 8), fg=C.muted, bg=C.bg).pack(side="right", padx=6)

    def generar_reporte():
        seleccionado = combo_activo.get()
        if not seleccionado:
            notificacion(contenedor, "Seleccione un activo primero.", "Aviso", "#EF4444")
            return
        id_activo = activos_dict[seleccionado]
        datos = obtener_historial_correctivo(id_activo)
        if not datos:
            notificacion(contenedor, "Este activo no tiene historial registrado.", "Sin data", "#EF4444")
            return
        ruta = generar_pdf_historial_activo(seleccionado, datos, contenedor)
        if ruta:
            notificacion(contenedor, "El reporte se generó correctamente.", "Reporte generado", C.success)

    btn_accion(footer, "🖨 Generar reporte de historial", generar_reporte, C.primary, C.primary_dark).pack(side="left")
    btn_accion(footer, "←  Cerrar", lambda: nav.ir_a("mantenimiento"), C.muted, C.grey_btn)
