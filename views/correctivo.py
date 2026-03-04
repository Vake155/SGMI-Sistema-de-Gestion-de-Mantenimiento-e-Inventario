import tkinter as tk
from tkinter import ttk
from datetime import datetime
from tkcalendar import DateEntry
from database import (
    obtener_lista_activos_simple, obtener_lista_productos_simple,
    registrar_mantenimiento_correctivo
)
from views.dialogs import notificacion
from ui_helpers import C, btn_accion


def construir_correctivo(contenedor: tk.Frame, nav):
    ventana = contenedor
    ventana.configure(bg="#F4F6F9")

    # ─── HEADER ───────────────────────────────────────────────────────────────
    header = tk.Frame(ventana, bg=C.primary, height=60)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="🔧  MANTENIMIENTO CORRECTIVO",
             font=("Segoe UI", 15, "bold"),
             fg="white", bg=C.primary).pack(side="left", padx=24, pady=16)
    tk.Label(header,
             text=f"📅  {datetime.now().strftime('%d/%m/%Y')}",
             font=("Segoe UI", 9), fg="#7BAFD4", bg=C.primary).pack(side="right", padx=24)

    # ─── CUERPO: dos columnas ─────────────────────────────────────────────────
    cuerpo = tk.Frame(ventana, bg=C.bg)
    cuerpo.pack(fill="both", expand=True, padx=24, pady=16)

    col_izq = tk.Frame(cuerpo, bg=C.bg)
    col_izq.pack(side="left", fill="both", expand=True, padx=(0, 10))

    col_der = tk.Frame(cuerpo, bg=C.bg)
    col_der.pack(side="left", fill="both", expand=True, padx=(10, 0))

    # ── HELPERS LOCALES ───────────────────────────────────────────────────────
    def _seccion(parent, titulo):
        wrapper = tk.Frame(parent, bg=C.bg)
        wrapper.pack(fill="both", expand=True, pady=(0, 12))
        tk.Label(wrapper, text=titulo,
                 font=("Segoe UI", 8, "bold"),
                 fg=C.muted, bg=C.bg).pack(anchor="w", pady=(0, 4))
        card = tk.Frame(wrapper, bg=C.surface,
                        highlightbackground=C.border, highlightthickness=1)
        card.pack(fill="both", expand=True)
        return card

    def _label_field(parent, text):
        tk.Label(parent, text=text,
                 font=("Segoe UI", 8, "bold"),
                 fg=C.muted, bg=C.surface).pack(anchor="w", padx=16, pady=(10, 2))

    def _entry_field(parent):
        e = tk.Entry(parent, font=("Segoe UI", 10),
                     bg=C.input, fg=C.text, relief="flat", bd=0,
                     highlightthickness=1, highlightbackground=C.border,
                     highlightcolor=C.accent, insertbackground=C.primary)
        e.pack(fill="x", padx=16, pady=(0, 4), ipady=6)
        return e

    def _combo_field(parent, values):
        var = tk.StringVar()
        cb  = ttk.Combobox(parent, textvariable=var, values=values,
                           state="readonly", font=("Segoe UI", 10))
        cb.pack(fill="x", padx=16, pady=(0, 10), ipady=4)
        return var, cb

    # ── COLUMNA IZQUIERDA ─────────────────────────────────────────────────────
    card_activo = _seccion(col_izq, "ACTIVO / EQUIPO")
    _label_field(card_activo, "Seleccionar activo *")

    activos_raw = obtener_lista_activos_simple()
    activos_dict = {}
    lista_activos = []
    for a in activos_raw:
        texto = f"{a[1]}"
        lista_activos.append(texto)
        activos_dict[texto] = a[0]

    activo_var, combo_activo = _combo_field(card_activo, lista_activos)

    card_desc = _seccion(col_izq, "DESCRIPCIÓN")
    _label_field(card_desc, "Descripción del trabajo realizado *")
    txt_descripcion = tk.Text(card_desc, height=6,
                               font=("Segoe UI", 10),
                               bg=C.input, fg=C.text, relief="flat", bd=0,
                               highlightthickness=1, highlightbackground=C.border,
                               highlightcolor=C.accent,
                               insertbackground=C.primary, wrap="word")
    txt_descripcion.pack(fill="x", padx=16, pady=(0, 12))

    card_fechas = _seccion(col_izq, "PERÍODO")
    _label_field(card_fechas, "Fecha inicio *")
    entry_inicio = DateEntry(card_fechas, date_pattern='yyyy-mm-dd',
                             font=("Segoe UI", 10),
                             background=C.primary, foreground="white",
                             headersbackground=C.primary_dark,
                             normalbackground=C.surface,
                             weekendbackground="#EBF4FF",
                             othermonthbackground=C.bg,
                             selectbackground=C.primary,
                             state="readonly")
    entry_inicio.pack(fill="x", padx=16, pady=(0, 4), ipady=6)

    _label_field(card_fechas, "Fecha fin *")
    entry_fin = DateEntry(card_fechas, date_pattern='yyyy-mm-dd',
                          font=("Segoe UI", 10),
                          background=C.primary, foreground="white",
                          headersbackground=C.primary_dark,
                          normalbackground=C.surface,
                          weekendbackground="#EBF4FF",
                          othermonthbackground=C.bg,
                          selectbackground=C.primary,
                          state="readonly")
    entry_fin.pack(fill="x", padx=16, pady=(0, 4), ipady=6)

    # ── COLUMNA DERECHA ───────────────────────────────────────────────────────
    card_prod = _seccion(col_der, "PRODUCTOS UTILIZADOS")

    _label_field(card_prod, "Producto")
    productos_raw = obtener_lista_productos_simple()
    productos_dict = {}
    lista_nombres = []
    for p in productos_raw:
        texto = f"{p[1]}  (Stock: {p[2]})"
        lista_nombres.append(texto)
        productos_dict[texto] = (p[0], p[2])

    prod_var, combo_productos = _combo_field(card_prod, lista_nombres)

    _label_field(card_prod, "Cantidad usada")
    entry_cantidad = _entry_field(card_prod)

    lista_usados = []

    def anadir_producto():
        seleccionado = combo_productos.get()
        if not seleccionado:
            notificacion(ventana, "Seleccione un producto.", "Error", "#EF4444")
            return
        try:
            cantidad_usada = int(entry_cantidad.get())
        except ValueError:
            notificacion(ventana, "Cantidad inválida.", "Error", "#EF4444")
            return
        id_producto, stock = productos_dict[seleccionado]
        if cantidad_usada <= 0:
            notificacion(ventana, "La cantidad debe ser mayor que 0.", "Error", "#EF4444")
            return
        if cantidad_usada > stock:
            notificacion(ventana, "Stock insuficiente.", "Error", "#EF4444")
            return
        lista_usados.append((id_producto, seleccionado, cantidad_usada))
        tree_productos.insert("", "end", values=(seleccionado, cantidad_usada))
        entry_cantidad.delete(0, "end")

    btn_add = tk.Button(card_prod, text="➕  Añadir producto",
                        command=anadir_producto,
                        font=("Segoe UI", 9, "bold"),
                        bg=C.primary_lt, fg="white",
                        activebackground=C.primary, activeforeground="white",
                        relief="flat", cursor="hand2", padx=12, pady=6)
    btn_add.pack(anchor="e", padx=16, pady=(0, 8))
    btn_add.bind("<Enter>", lambda e: btn_add.config(bg=C.primary))
    btn_add.bind("<Leave>", lambda e: btn_add.config(bg=C.primary_lt))

    tk.Label(card_prod, text="PRODUCTOS AÑADIDOS",
             font=("Segoe UI", 8, "bold"),
             fg=C.muted, bg=C.surface).pack(anchor="w", padx=16, pady=(4, 4))

    frame_tree = tk.Frame(card_prod, bg=C.surface)
    frame_tree.pack(fill="both", expand=True, padx=16, pady=(0, 12))

    style = ttk.Style()
    style.theme_use("default")
    style.configure("MC.Treeview",
                    background=C.surface, fieldbackground=C.surface,
                    rowheight=28, font=("Segoe UI", 9))
    style.configure("MC.Treeview.Heading",
                    background=C.primary, foreground="white",
                    font=("Segoe UI", 9, "bold"), relief="flat")
    style.map("MC.Treeview.Heading", background=[("active", C.primary_dark)])
    style.map("MC.Treeview",         background=[("selected", "#D6E8F7")])

    tree_productos = ttk.Treeview(frame_tree, columns=("Producto", "Cantidad"),
                                   show="headings", height=6, style="MC.Treeview")
    tree_productos.heading("Producto",  text="Producto")
    tree_productos.heading("Cantidad",  text="Cantidad")
    tree_productos.column("Producto", width=240, anchor="w")
    tree_productos.column("Cantidad", width=80,  anchor="center")
    tree_productos.pack(side="left", fill="both", expand=True)

    sb = ttk.Scrollbar(frame_tree, orient="vertical", command=tree_productos.yview)
    tree_productos.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")

    # ── FOOTER ────────────────────────────────────────────────────────────────
    footer = tk.Frame(ventana, bg=C.bg)
    footer.pack(fill="x", padx=24, pady=(0, 16))

    def guardar():
        activo_sel = combo_activo.get()
        if not activo_sel:
            notificacion(ventana, "Debe seleccionar un activo.",
                         titulo="Campo obligatorio", color_acento="#F59E0B")
            return
        id_activo = activos_dict[activo_sel]
        descripcion = txt_descripcion.get("1.0", "end").strip()
        if not descripcion:
            notificacion(ventana, "La descripción es obligatoria.",
                         titulo="Campo obligatorio", color_acento="#F59E0B")
            return

        fecha_inicio_str = entry_inicio.get()
        fecha_fin_str    = entry_fin.get()

        fecha_inicio_obj = datetime.strptime(fecha_inicio_str, "%Y-%m-%d").date()
        fecha_fin_obj    = datetime.strptime(fecha_fin_str, "%Y-%m-%d").date()

        if fecha_fin_obj < fecha_inicio_obj:
            notificacion(ventana,
                         "La fecha de fin no puede ser anterior a la de inicio.",
                         titulo="Fechas incorrectas", color_acento="#EF4444")
            return

        try:
            registrar_mantenimiento_correctivo(
                id_activo, descripcion,
                fecha_inicio_str, fecha_fin_str,
                lista_usados
            )
            notificacion(ventana, "Mantenimiento registrado correctamente.",
                         titulo="Guardado", color_acento="#22C55E")
            nav.ir_a("mantenimiento")
        except Exception as ex:
            notificacion(ventana, str(ex), titulo="Error", color_acento="#EF4444")

    def salir():
        nav.ir_a("mantenimiento")

    btn_accion(footer, "✅  Guardar mantenimiento", guardar, C.success, C.success_dark)
    btn_accion(footer, "✕  Cancelar", salir, C.muted, C.grey_btn)
