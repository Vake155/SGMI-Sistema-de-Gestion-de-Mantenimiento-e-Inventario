from database import (
    obtener_productos, obtener_producto_por_id,
    insertar_producto, actualizar_producto,
    eliminar_producto_db, modificar_cantidad_producto,
    existe_producto_con_nombre
)
from generador import generar_pdf_productos
from ui_helpers import *
from views.dialogs import notificacion, confirmacion_aviso


def construir_inventario(contenedor: tk.Frame, nav):
    nombre_empresa = nav.empresa.nombre_empresa
    contenedor.configure(bg=C.bg)
    orden_actual = {"col": None, "reverse": False}

    # ─── HEADER ───────────────────────────────────────────────────────────────
    header = tk.Frame(contenedor, bg=C.primary, height=60)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="📦  GESTIÓN DE INVENTARIO",
             font=("Segoe UI", 15, "bold"), fg="white", bg=C.primary).pack(side="left", padx=24, pady=16)
    tk.Label(header, text=nombre_empresa, font=("Segoe UI", 9),
             fg="#7BAFD4", bg=C.primary).pack(side="right", padx=24)

    # ─── TOOLBAR ──────────────────────────────────────────────────────────────
    toolbar = tk.Frame(contenedor, bg=C.surface,
                       highlightbackground=C.border, highlightthickness=1, height=52)
    toolbar.pack(fill="x")
    toolbar.pack_propagate(False)
    tk.Label(toolbar, text="🔍", font=("Segoe UI", 11), bg=C.surface, fg=C.muted).pack(side="left", padx=(16, 4), pady=14)
    entry_busqueda = tk.Entry(toolbar, font=("Segoe UI", 10), bg=C.input, fg=C.text,
                              relief="flat", bd=0, highlightthickness=1,
                              highlightbackground=C.border, highlightcolor=C.primary_lt,
                              insertbackground=C.primary, width=30)
    entry_busqueda.pack(side="left", ipady=5, pady=10)
    tk.Label(toolbar, text="Buscar producto", font=("Segoe UI", 8),
             fg=C.muted, bg=C.surface).pack(side="left", padx=(6, 0))

    # ─── TABLA ────────────────────────────────────────────────────────────────
    frame_tabla = tk.Frame(contenedor, bg=C.bg)
    frame_tabla.pack(fill="both", expand=True, padx=20, pady=(12, 0))

    columnas = ("Nombre", "Descripción", "Cantidad", "Código")
    style = ttk.Style()
    style.theme_use("default")
    style.configure("INV.Treeview", background=C.surface, fieldbackground=C.surface,
                    rowheight=30, font=("Segoe UI", 9))
    style.configure("INV.Treeview.Heading", background=C.primary, foreground="white",
                    font=("Segoe UI", 9, "bold"), relief="flat")
    style.map("INV.Treeview.Heading", background=[("active", C.primary_dark)])
    style.map("INV.Treeview",         background=[("selected", "#D6E8F7")])

    tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=15, style="INV.Treeview")
    for col in columnas:
        tree.heading(col, text=col, command=lambda c=col: ordenar_por_columna(c))
        tree.column(col, width=250, anchor="center")
    tree.pack(side="left", fill="both", expand=True)

    scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    def cargar_tabla(filtro=""):
        tree.delete(*tree.get_children())
        for fila in obtener_productos(filtro):
            tree.insert("", "end", iid=fila[0], values=fila[1:])

    def ordenar_por_columna(columna):
        datos = [(tree.set(k, columna), k) for k in tree.get_children("")]
        if orden_actual["col"] == columna:
            orden_actual["reverse"] = not orden_actual["reverse"]
        else:
            orden_actual["reverse"] = False
        orden_actual["col"] = columna
        if columna == "Cantidad":
            datos.sort(key=lambda t: int(t[0]) if t[0] else 0, reverse=orden_actual["reverse"])
        else:
            datos.sort(reverse=orden_actual["reverse"])
        for index, (val, k) in enumerate(datos):
            tree.move(k, "", index)

    entry_busqueda.bind("<KeyRelease>", lambda e: cargar_tabla(entry_busqueda.get()))

    def eliminar_producto():
        sel = tree.selection()
        if not sel:
            notificacion(contenedor, "Selecciona un producto para eliminar.", "Aviso", "#22C55E")
            return
        if confirmacion_aviso(contenedor, "¿Seguro que desea eliminarlo?"):
            try:
                eliminar_producto_db(sel[0])
                cargar_tabla()
            except Exception as ex:
                notificacion(contenedor, f"Error al eliminar: {ex}", "Error", C.danger)

    def modificar_cantidad(cambio):
        sel = tree.selection()
        if not sel:
            notificacion(contenedor, "Selecciona un producto para cambiar su cantidad.", "Aviso", "#22C55E")
            return
        try:
            modificar_cantidad_producto(sel[0], cambio)
            cargar_tabla()
        except Exception as ex:
            notificacion(contenedor, f"Error al modificar cantidad: {ex}", "Error", C.danger)

    def ventana_editar(id_producto=None):
        form, body, pie = make_form(contenedor, "Editar Producto" if id_producto else "Nuevo Producto", ancho=460, alto=440)
        body.columnconfigure(1, weight=1)
        e_nombre   = make_entry(body, 0, "NOMBRE*")
        e_desc     = make_entry(body, 1, "DESCRIPCIÓN")
        e_cantidad = make_entry(body, 2, "CANTIDAD*")
        e_codigo   = make_entry(body, 3, "CÓDIGO DE BARRAS")

        if id_producto:
            fila = obtener_producto_por_id(id_producto)
            if fila:
                for entry, val in zip([e_nombre, e_desc, e_cantidad, e_codigo], fila):
                    entry.insert(0, val if val is not None else "")

        def guardar():
            nombre = e_nombre.get().strip()
            cantidad_txt = e_cantidad.get().strip()
            if not nombre:
                notificacion(form, "El nombre del producto no puede estar vacío.", "Campo obligatorio", "#F59E0B")
                return
            if not cantidad_txt:
                notificacion(form, "La cantidad del producto no puede estar vacía.", "Campo obligatorio", "#F59E0B")
                return
            try:
                cantidad = int(cantidad_txt)
                desc = e_desc.get()
                codigo = e_codigo.get()
            except ValueError:
                notificacion(form, "La cantidad debe ser un número entero.", "Valor inválido", "#EF4444")
                return
            if existe_producto_con_nombre(nombre, excluir_id=id_producto):
                notificacion(form, f"Ya existe un producto con el nombre «{nombre}».\nCambia el nombre e inténtalo de nuevo.", "Nombre duplicado", "#F59E0B")
                return
            try:
                if id_producto:
                    actualizar_producto(id_producto, nombre, desc, cantidad, codigo)
                else:
                    insertar_producto(nombre, desc, cantidad, codigo)
                form.destroy()
                cargar_tabla()
            except Exception as ex:
                notificacion(form, f"Error al guardar: {ex}", "Error", C.danger)

        btn_secundario(pie, "Cancelar", form.destroy)
        btn_primario(pie, "Guardar", guardar)

    def editar_producto():
        sel = tree.selection()
        if not sel:
            notificacion(contenedor, "Selecciona un producto para editar.", "Aviso", "#22C55E")
            return
        ventana_editar(sel[0])

    def generar_pdf():
        datos = obtener_productos()
        if generar_pdf_productos(contenedor, datos):
            notificacion(contenedor, "PDF generado correctamente.", "Exportación completada", C.success)

    # ─── FOOTER ───────────────────────────────────────────────────────────────
    footer = tk.Frame(contenedor, bg=C.bg)
    footer.pack(fill="x", padx=20, pady=14)

    btn_accion(footer, "➕  Añadir",              lambda: ventana_editar(),           C.primary, C.primary_dark)
    btn_accion(footer, "✏️  Editar",               editar_producto,                    C.primary, C.primary_dark)
    btn_accion(footer, "🗑  Eliminar",             eliminar_producto,                  C.danger,  C.danger_dark)
    btn_accion(footer, "▲  + Cantidad",           lambda: modificar_cantidad(1),      C.blue,    C.blue_dark)
    btn_accion(footer, "▼  - Cantidad",           lambda: modificar_cantidad(-1),     C.blue,    C.blue_dark)
    btn_accion(footer, "🖨  Generar listado",      generar_pdf,                        C.primary, C.primary_dark)
    btn_accion(footer, "←  Volver",               lambda: nav.ir_a("menu"),           C.muted,   C.grey_btn)

    cargar_tabla()
