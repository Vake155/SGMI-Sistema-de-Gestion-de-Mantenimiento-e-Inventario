from database import (
    obtener_activos, obtener_activo_por_id,
    insertar_activo, actualizar_activo, eliminar_activo_db,
    existe_activo_identico
)
from views.dialogs import notificacion, confirmacion_aviso
from generador import generar_pdf_activos
from ui_helpers import *


def construir_activos(contenedor: tk.Frame, nav):
    nombre_empresa = nav.empresa.nombre_empresa
    contenedor.configure(bg=C.bg)
    orden_actual = {"col": None, "reverse": False}

    header = tk.Frame(contenedor, bg=C.primary, height=60)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="🔩  GESTIÓN DE ACTIVOS / EQUIPOS",
             font=("Segoe UI", 15, "bold"), fg="white", bg=C.primary).pack(side="left", padx=24, pady=16)
    tk.Label(header, text=nombre_empresa, font=("Segoe UI", 9),
             fg="#7BAFD4", bg=C.primary).pack(side="right", padx=24)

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
    tk.Label(toolbar, text="Buscar activo / equipo", font=("Segoe UI", 8),
             fg=C.muted, bg=C.surface).pack(side="left", padx=(6, 0))

    frame_tabla = tk.Frame(contenedor, bg=C.bg)
    frame_tabla.pack(fill="both", expand=True, padx=20, pady=(12, 0))

    columnas = ("Nombre", "Descripción", "Año", "Modelo", "Nº Serie", "kw")
    style = ttk.Style()
    style.theme_use("default")
    style.configure("AE.Treeview", background=C.surface, fieldbackground=C.surface,
                    rowheight=30, font=("Segoe UI", 9))
    style.configure("AE.Treeview.Heading", background=C.primary, foreground="white",
                    font=("Segoe UI", 9, "bold"), relief="flat")
    style.map("AE.Treeview.Heading", background=[("active", C.primary_dark)])
    style.map("AE.Treeview",         background=[("selected", "#D6E8F7")])

    tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=15, style="AE.Treeview")
    for col in columnas:
        tree.heading(col, text=col, command=lambda c=col: ordenar_por_columna(c))
        tree.column(col, width=180, anchor="center")
    tree.pack(side="left", fill="both", expand=True)
    scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    def cargar_tabla(filtro=""):
        tree.delete(*tree.get_children())
        for fila in obtener_activos(filtro):
            id_, nombre, desc, anio, modelo, n_serie, kw = fila
            tree.insert("", "end", iid=id_, values=(nombre, desc, anio, modelo, n_serie, kw))

    def ordenar_por_columna(columna):
        datos = [(tree.set(k, columna), k) for k in tree.get_children("")]
        if orden_actual["col"] == columna:
            orden_actual["reverse"] = not orden_actual["reverse"]
        else:
            orden_actual["reverse"] = False
        orden_actual["col"] = columna
        if columna == "kw":
            datos.sort(key=lambda t: float(t[0]) if t[0] else 0, reverse=orden_actual["reverse"])
        elif columna == "Año":
            datos.sort(key=lambda t: int(t[0]) if t[0] else 0, reverse=orden_actual["reverse"])
        else:
            datos.sort(reverse=orden_actual["reverse"])
        for index, (val, k) in enumerate(datos):
            tree.move(k, "", index)

    entry_busqueda.bind("<KeyRelease>", lambda e: cargar_tabla(entry_busqueda.get()))

    def eliminar_activo():
        sel = tree.selection()
        if not sel:
            notificacion(contenedor, "Selecciona un activo para eliminar.", "Aviso", "#22C55E")
            return
        if confirmacion_aviso(contenedor, "¿Seguro que desea eliminarlo?"):
            try:
                eliminar_activo_db(sel[0])
                cargar_tabla()
            except Exception as ex:
                notificacion(contenedor, f"Error al eliminar: {ex}", "Error", C.danger)

    def ventana_editar(id_activo=None):
        form, body, footer_f = make_form(contenedor, "Editar Activo" if id_activo else "Nuevo Activo", ancho=460, alto=520)
        body.columnconfigure(1, weight=1)
        e_nombre = make_entry(body, 0, "NOMBRE *")
        e_desc   = make_entry(body, 1, "DESCRIPCIÓN")
        e_anio   = make_entry(body, 2, "AÑO")
        e_modelo = make_entry(body, 3, "MODELO")
        e_nserie = make_entry(body, 4, "Nº SERIE")
        e_kw     = make_entry(body, 5, "kW")

        if id_activo:
            fila = obtener_activo_por_id(id_activo)
            if fila:
                for entry, val in zip([e_nombre, e_desc, e_anio, e_modelo, e_nserie, e_kw], fila):
                    entry.insert(0, val if val is not None else "")

        def guardar():
            nombre = e_nombre.get().strip()
            if not nombre:
                notificacion(form, "El nombre del activo es obligatorio.", "Campo obligatorio", "#EF4444")
                return
            try:
                desc    = e_desc.get()
                anio    = int(e_anio.get())  if e_anio.get()  else None
                modelo  = e_modelo.get()
                n_serie = e_nserie.get()
                kw      = float(e_kw.get()) if e_kw.get()   else None
            except ValueError:
                notificacion(form, "Año debe ser entero y kW un número.", "Valor inválido", "#EF4444")
                return
            if existe_activo_identico(nombre, desc, anio, modelo, n_serie, kw, excluir_id=id_activo):
                notificacion(form, "Ya existe un activo con exactamente los mismos data.\nModifica al menos un campo para continuar.", "Activo duplicado", "#F59E0B")
                return
            try:
                if id_activo:
                    actualizar_activo(id_activo, nombre, desc, anio, modelo, n_serie, kw)
                else:
                    insertar_activo(nombre, desc, anio, modelo, n_serie, kw)
                form.destroy()
                cargar_tabla()
            except Exception as ex:
                notificacion(form, f"Error al guardar: {ex}", "Error", C.danger)

        btn_secundario(footer_f, "Cancelar", form.destroy)
        btn_primario(footer_f, "Guardar", guardar)

    def editar_activo():
        sel = tree.selection()
        if not sel:
            notificacion(contenedor, "Selecciona un activo para editar.", "Aviso", "#22C55E")
            return
        ventana_editar(sel[0])

    def generar_pdf():
        datos = obtener_activos()
        if generar_pdf_activos(contenedor, datos):
            notificacion(contenedor, "PDF generado correctamente.", "Exportación completada", C.success)

    footer = tk.Frame(contenedor, bg=C.bg)
    footer.pack(fill="x", padx=20, pady=14)
    btn_accion(footer, "➕  Añadir",            lambda: ventana_editar(),              C.primary, C.primary_dark)
    btn_accion(footer, "✏️  Editar",             editar_activo,                         C.primary, C.primary_dark)
    btn_accion(footer, "🗑  Eliminar",           eliminar_activo,                       C.danger,  C.danger_dark)
    btn_accion(footer, "🖨  Generar listado",    generar_pdf,                           C.primary, C.primary_dark)
    btn_accion(footer, "←  Volver",             lambda: nav.ir_a("mantenimiento"),     C.muted,   C.grey_btn)

    cargar_tabla()
