from datetime import datetime
from tkcalendar import DateEntry
from database import (
    obtener_incidencias, obtener_incidencia_por_id,
    insertar_incidencia, actualizar_incidencia, eliminar_incidencia_db
)
from views.dialogs import notificacion, confirmacion_aviso
from ui_helpers import *


def construir_incidencias(contenedor: tk.Frame, nav):
    contenedor.configure(bg=C.bg)
    orden_actual    = {"col": None, "reverse": False}
    solo_pendientes = {"activo": False}

    # ─── HEADER ───────────────────────────────────────────────────────────────
    header = tk.Frame(contenedor, bg=C.primary, height=60)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="⚠️  GESTIÓN DE INCIDENCIAS",
             font=("Segoe UI", 15, "bold"), fg="white", bg=C.primary).pack(side="left", padx=24, pady=16)
    tk.Label(header, text=f"📅  {datetime.now().strftime('%d/%m/%Y')}",
             font=("Segoe UI", 9), fg="#7BAFD4", bg=C.primary).pack(side="right", padx=24)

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
    tk.Label(toolbar, text="Buscar incidencia", font=("Segoe UI", 8),
             fg=C.muted, bg=C.surface).pack(side="left", padx=(6, 0))

    btn_pendientes = tk.Button(toolbar, text="🔴  Ver No Resueltas",
                               font=("Segoe UI", 9, "bold"), bg=C.warning, fg="white",
                               activebackground="#D97706", activeforeground="white",
                               relief="flat", cursor="hand2", padx=14, pady=6)
    btn_pendientes.pack(side="right", padx=16, pady=8)
    btn_pendientes.bind("<Enter>", lambda e: btn_pendientes.config(bg="#D97706"))
    btn_pendientes.bind("<Leave>", lambda e: btn_pendientes.config(
        bg=C.warning if not solo_pendientes["activo"] else C.primary))

    # ─── TABLA ────────────────────────────────────────────────────────────────
    frame_tabla = tk.Frame(contenedor, bg=C.bg)
    frame_tabla.pack(fill="both", expand=True, padx=20, pady=(12, 0))

    columnas = ("Nombre", "Gravedad", "Descripción", "Fecha", "Estado", "Personal")
    style = ttk.Style()
    style.theme_use("default")
    style.configure("INC.Treeview", background=C.surface, fieldbackground=C.surface,
                    rowheight=30, font=("Segoe UI", 9))
    style.configure("INC.Treeview.Heading", background=C.primary, foreground="white",
                    font=("Segoe UI", 9, "bold"), relief="flat")
    style.map("INC.Treeview.Heading", background=[("active", C.primary_dark)])
    style.map("INC.Treeview",         background=[("selected", "#D6E8F7")])

    tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=15, style="INC.Treeview")
    for col in columnas:
        tree.heading(col, text=col, command=lambda c=col: ordenar_por_columna(c))
        tree.column(col, width=180, anchor="center")
    tree.pack(side="left", fill="both", expand=True)
    tree.tag_configure("Muy Grave", foreground=C.danger, font=("Segoe UI", 9, "bold"))
    tree.tag_configure("Grave",     foreground=C.warning)
    tree.tag_configure("Resuelta",  foreground="#22C55E")

    scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    def cargar_tabla(filtro=""):
        tree.delete(*tree.get_children())
        for fila in obtener_incidencias(filtro, solo_pendientes["activo"]):
            id_, nombre, gravedad, desc, fecha, estado, personal = fila
            tag = estado if estado == "Resuelta" else gravedad
            tree.insert("", "end", iid=id_,
                        values=(nombre, gravedad, desc, fecha, estado, personal), tags=(tag,))

    def ordenar_por_columna(columna):
        datos = [(tree.set(k, columna), k) for k in tree.get_children("")]
        if orden_actual["col"] == columna:
            orden_actual["reverse"] = not orden_actual["reverse"]
        else:
            orden_actual["reverse"] = False
        orden_actual["col"] = columna
        datos.sort(reverse=orden_actual["reverse"])
        for index, (val, k) in enumerate(datos):
            tree.move(k, "", index)

    entry_busqueda.bind("<KeyRelease>", lambda e: cargar_tabla(entry_busqueda.get()))

    def toggle_pendientes():
        solo_pendientes["activo"] = not solo_pendientes["activo"]
        if solo_pendientes["activo"]:
            btn_pendientes.config(text="✅  Ver Todas", bg=C.primary, activebackground=C.primary_dark)
            btn_pendientes.bind("<Leave>", lambda e: btn_pendientes.config(bg=C.primary))
        else:
            btn_pendientes.config(text="🔴  Ver No Resueltas", bg=C.warning, activebackground="#D97706")
            btn_pendientes.bind("<Leave>", lambda e: btn_pendientes.config(bg=C.warning))
        cargar_tabla()

    btn_pendientes.config(command=toggle_pendientes)

    def eliminar():
        sel = tree.selection()
        if not sel:
            notificacion(contenedor, "Debes seleccionar una incidencia para eliminar", "Aviso", "#22C55E")
            return
        if confirmacion_aviso(contenedor, "¿Seguro que desea eliminarla?"):
            try:
                eliminar_incidencia_db(sel[0])
                cargar_tabla()
            except Exception as ex:
                notificacion(contenedor, f"Error al eliminar: {ex}", "Error", C.danger)

    def ventana_editar(id_incidencia=None):
        form, body, pie = make_form(contenedor, "Editar Incidencia" if id_incidencia else "Nueva Incidencia", ancho=480, alto=620)
        body.columnconfigure(1, weight=1)
        e_nombre = make_entry(body, 0, "NOMBRE INCIDENCIA *")
        grav_var, _ = make_combo(body, 1, "GRAVEDAD *", ["Leve", "Grave", "Muy Grave"])
        e_desc = make_entry(body, 2, "DESCRIPCIÓN")
        tk.Label(body, text="FECHA *", font=("Segoe UI", 8, "bold"),
                 fg=C.muted, bg=C.surface).grid(row=3, column=0, sticky="w", pady=(10, 2))
        date_entry = DateEntry(body, date_pattern='yyyy-mm-dd', font=("Segoe UI", 10),
                               background=C.primary, foreground="white",
                               headersbackground=C.primary_dark)
        date_entry.grid(row=3, column=1, sticky="ew", padx=(12, 0), pady=(10, 2), ipady=4)
        e_hora = make_entry(body, 4, "HORA (HH:MM) *")
        e_hora.insert(0, "08:00")
        est_var, _ = make_combo(body, 5, "ESTADO *", ["Abierta", "En Proceso", "Esperando Repuesto", "Resuelta"])
        e_personal = make_entry(body, 6, "PERSONAL ASIGNADO")

        if id_incidencia:
            fila = obtener_incidencia_por_id(id_incidencia)
            if fila:
                e_nombre.insert(0, fila[0])
                grav_var.set(fila[1])
                e_desc.insert(0, fila[2] or "")
                try:
                    fecha_obj = datetime.strptime(fila[3], "%Y-%m-%d %H:%M")
                    date_entry.set_date(fecha_obj.date())
                    e_hora.delete(0, tk.END)
                    e_hora.insert(0, fecha_obj.strftime("%H:%M"))
                except ValueError:
                    pass
                est_var.set(fila[4])
                e_personal.insert(0, fila[5] or "")

        def guardar():
            nombre   = e_nombre.get().strip()
            gravedad = grav_var.get()
            desc     = e_desc.get().strip()
            fecha    = date_entry.get()
            hora     = e_hora.get().strip()
            estado   = est_var.get()
            personal = e_personal.get().strip()
            if not nombre or not gravedad or not fecha or not hora or not estado:
                notificacion(form, "Todos los campos son obligatorios excepto Descripción y Personal.", "Error", "#EF4444")
                return
            try:
                fecha_final = f"{fecha} {hora}"
                datetime.strptime(fecha_final, "%Y-%m-%d %H:%M")
            except ValueError:
                notificacion(form, "Formato de hora inválido (HH:MM).", "Error", "#EF4444")
                return
            try:
                if id_incidencia:
                    actualizar_incidencia(id_incidencia, nombre, gravedad, desc, fecha_final, estado, personal)
                else:
                    insertar_incidencia(nombre, gravedad, desc, fecha_final, estado, personal)
                form.destroy()
                cargar_tabla()
            except Exception as ex:
                notificacion(form, f"Error al guardar: {ex}", "Error", C.danger)

        btn_secundario(pie, "Cancelar", form.destroy)
        btn_primario(pie, "Guardar", guardar)

    def editar():
        sel = tree.selection()
        if not sel:
            notificacion(contenedor, "Debes seleccionar una incidencia para editar.", "Aviso", "#22C55E")
            return
        ventana_editar(sel[0])

    footer = tk.Frame(contenedor, bg=C.bg)
    footer.pack(fill="x", padx=20, pady=14)
    btn_accion(footer, "➕  Añadir",  lambda: ventana_editar(), C.primary, C.primary_dark)
    btn_accion(footer, "✏️  Editar",  editar,                   C.primary, C.primary_dark)
    btn_accion(footer, "🗑  Eliminar", eliminar,                C.danger,  C.danger_dark)
    btn_accion(footer, "←  Volver",  lambda: nav.ir_a("menu"), C.muted,   C.grey_btn)

    cargar_tabla()
