from datetime import timedelta, datetime
from views.dialogs import notificacion, confirmacion_aviso
from database import (
    obtener_preventivos, obtener_preventivo_por_id,
    insertar_preventivo, actualizar_preventivo,
    eliminar_preventivo_db, cambiar_activa_preventivo,
    actualizar_estados_preventivos, completar_preventivo
)
from tkcalendar import Calendar
from ui_helpers import *

def construir_preventivo(contenedor: tk.Frame, nav):
    ventana = contenedor
    ventana.configure(bg="#F4F6F9")

    # ─── HEADER ───────────────────────────────────────────────────────────────
    header = tk.Frame(ventana, bg=C.primary, height=60)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="🛡️  MONITOR DE MANTENIMIENTO PREVENTIVO",
             font=("Segoe UI", 15, "bold"),
             fg="white", bg=C.primary).pack(side="left", padx=24, pady=15)
    tk.Label(header, text=f"📅  {datetime.now().strftime('%d/%m/%Y')}",
             font=("Segoe UI", 9), fg="#C4B5E8", bg=C.primary).pack(side="right", padx=24)

    # ─── KPI BAR ──────────────────────────────────────────────────────────────
    kpi_bar = tk.Frame(ventana, bg=C.surface,
                       highlightbackground=C.border, highlightthickness=1, height=56)
    kpi_bar.pack(fill="x")
    kpi_bar.pack_propagate(False)

    lbl_kpi_vencidas    = tk.Label(kpi_bar, text="🔴  Vencidas: —",    font=("Segoe UI", 9, "bold"), fg=C.danger,  bg=C.surface)
    lbl_kpi_vencidas.pack(side="left", padx=(24, 0), pady=16)
    tk.Frame(kpi_bar, bg=C.border, width=1).pack(side="left", fill="y", padx=18, pady=12)
    lbl_kpi_pendientes  = tk.Label(kpi_bar, text="🟡  Pendientes: —",  font=("Segoe UI", 9, "bold"), fg=C.warning, bg=C.surface)
    lbl_kpi_pendientes.pack(side="left", pady=16)
    tk.Frame(kpi_bar, bg=C.border, width=1).pack(side="left", fill="y", padx=18, pady=12)
    lbl_kpi_completadas = tk.Label(kpi_bar, text="🟢  Completadas: —", font=("Segoe UI", 9, "bold"), fg=C.success, bg=C.surface)
    lbl_kpi_completadas.pack(side="left", pady=16)
    tk.Frame(kpi_bar, bg=C.border, width=1).pack(side="left", fill="y", padx=18, pady=12)
    lbl_kpi_total       = tk.Label(kpi_bar, text="Total: —",           font=("Segoe UI", 9),         fg=C.muted,   bg=C.surface)
    lbl_kpi_total.pack(side="left", pady=16)
    tk.Label(kpi_bar, text="💡 Clic en 🟢/⚪ para activar/desactivar   |   Doble clic para ver detalle",
             font=("Segoe UI", 8), fg=C.muted, bg=C.surface).pack(side="right", padx=20)

    # ─── TABLA ────────────────────────────────────────────────────────────────
    frame_tabla = tk.Frame(ventana, bg=C.bg)
    frame_tabla.pack(fill="both", expand=True, padx=20, pady=(12, 0))

    columnas = ("Activo", "Nombre", "Frecuencia", "Próxima", "Estado")

    style = ttk.Style()
    style.theme_use("default")
    style.configure("MP.Treeview", background=C.surface, fieldbackground=C.surface,
                    rowheight=32, font=("Segoe UI", 9))
    style.configure("MP.Treeview.Heading", background=C.primary, foreground="white",
                    font=("Segoe UI", 9, "bold"), relief="flat")
    style.map("MP.Treeview.Heading", background=[("active", C.primary_dark)])
    style.map("MP.Treeview",         background=[("selected", "#EDE8FA")])

    tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=15, style="MP.Treeview")
    for col in columnas:
        tree.heading(col, text=col)
    tree.column("Activo",     width=70,  anchor="center")
    tree.column("Nombre",     width=320)
    tree.column("Frecuencia", width=150, anchor="center")
    tree.column("Próxima",    width=160, anchor="center")
    tree.column("Estado",     width=130, anchor="center")
    tree.pack(side="left", fill="both", expand=True)

    sb = ttk.Scrollbar(frame_tabla, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")

    tree.tag_configure("Vencido",    foreground=C.danger,  font=("Segoe UI", 9, "bold"))
    tree.tag_configure("Pendiente",  foreground=C.warning)
    tree.tag_configure("Completado", foreground=C.success)
    tree.tag_configure("Inactivo",   foreground=C.muted)

    # ─── UTILIDADES DE FECHA ──────────────────────────────────────────────────
    def calcular_proxima(fecha_base_str, frecuencia):
        fecha  = datetime.strptime(fecha_base_str, "%Y-%m-%d").date()
        deltas = {
            "Semanal":    timedelta(days=7),
            "Mensual":    timedelta(days=30),
            "Trimestral": timedelta(days=90),
            "Semestral":  timedelta(days=180),
            "Anual":      timedelta(days=365),
        }
        return fecha + deltas.get(frecuencia, timedelta(0))

    def avanzar_ciclo_hasta_futuro(fecha_str, frecuencia):
        hoy  = datetime.now().date()
        base = datetime.strptime(fecha_str, "%Y-%m-%d").date()
        while base <= hoy:
            base = calcular_proxima(base.strftime("%Y-%m-%d"), frecuencia)
        return base

    # ─── CARGAR TABLA ─────────────────────────────────────────────────────────
    def cargar_tabla():
        actualizar_estados_preventivos(datetime.now().date().strftime("%Y-%m-%d"))
        tree.delete(*tree.get_children())
        datos = obtener_preventivos()
        hoy = datetime.now().date()
        n_vencidas = n_pendientes = n_completadas = 0

        for fila in datos:
            id_, nombre, frecuencia, fecha_proxima, estado, activa = fila
            if activa == 0:
                tag    = "Inactivo"
                activo = "⚪"
            else:
                activo = "🟢"
                tag    = estado
                if   estado == "Vencido":    n_vencidas    += 1
                elif estado == "Pendiente":  n_pendientes  += 1
                elif estado == "Completado": n_completadas += 1

            if fecha_proxima:
                try:
                    dt   = datetime.strptime(fecha_proxima, "%Y-%m-%d").date()
                    dias = (dt - hoy).days
                    fecha_display = (f"{fecha_proxima}  ⚠️"
                                     if activa == 1 and estado == "Pendiente"
                                     and 0 <= dias <= 7
                                     else fecha_proxima)
                except ValueError:
                    fecha_display = fecha_proxima
            else:
                fecha_display = "Sin fecha"

            tree.insert("", "end", iid=str(id_),
                        values=(activo, nombre, frecuencia, fecha_display, estado),
                        tags=(tag,))

        total = len(datos)
        lbl_kpi_vencidas.config(text=f"🔴  Vencidas: {n_vencidas}")
        lbl_kpi_pendientes.config(text=f"🟡  Pendientes: {n_pendientes}")
        lbl_kpi_completadas.config(text=f"🟢  Completadas: {n_completadas}")
        lbl_kpi_total.config(text=f"Total tareas: {total}")

    # ─── NUEVA TAREA ──────────────────────────────────────────────────────────
    def nueva_tarea():
        form, body, cabeza = make_form(ventana, "Nueva Tarea",
                                       "Registro de mantenimiento preventivo",
                                       ancho=480, alto=500)
        body.columnconfigure(1, weight=1)

        e_nombre = make_entry(body, 0, "NOMBRE DE LA TAREA *")
        e_equipo = make_entry(body, 1, "EQUIPO / ACTIVO")
        frec_var, _ = make_combo(body, 2, "FRECUENCIA *",
                                 ["Semanal", "Mensual", "Trimestral", "Semestral", "Anual"])

        tk.Frame(body, bg=C.border, height=1).grid(row=4, column=0, columnspan=2, sticky="ew", pady=(16, 0))
        lbl_fecha = tk.Label(body, text="", font=("Segoe UI", 9, "italic"),
                             fg=C.primary_lt, bg=C.surface)
        lbl_fecha.grid(row=5, column=0, columnspan=2, sticky="w", pady=(6, 0))

        def _on_frec(*_):
            if frec_var.get():
                prox = calcular_proxima(datetime.now().date().strftime("%Y-%m-%d"), frec_var.get())
                lbl_fecha.config(text=f"📆  Primera ejecución: {prox.strftime('%d/%m/%Y')}")
        frec_var.trace_add("write", _on_frec)

        def guardar():
            nombre     = e_nombre.get().strip()
            frecuencia = frec_var.get()
            if not nombre or not frecuencia:
                notificacion(form, "Nombre y frecuencia son obligatorios.",
                             "Campo obligatorio", "#EF4444")
                return
            hoy           = datetime.now().date()
            fecha_proxima = calcular_proxima(hoy.strftime("%Y-%m-%d"), frecuencia)
            try:
                insertar_preventivo(nombre, e_equipo.get().strip(), "",
                                    frecuencia, hoy.strftime("%Y-%m-%d"),
                                    fecha_proxima.strftime("%Y-%m-%d"), "Pendiente")
                form.destroy()
                cargar_tabla()
            except Exception as ex:
                notificacion(form, f"Error al guardar: {ex}", "Error", C.danger)

        btn_secundario(cabeza, "Cancelar", form.destroy)
        btn_primario(cabeza, "Guardar tarea", guardar)

    # ─── EDITAR TAREA ─────────────────────────────────────────────────────────
    def editar_tarea():
        item = tree.selection()
        if not item:
            notificacion(ventana, "Selecciona una tarea para editar.", "Aviso", "#22C55E")
            return
        item_id = item[0]

        fila = obtener_preventivo_por_id(item_id)
        if not fila:
            return
        # fila: (id, nombre, equipo, descripcion, frecuencia, fecha_ultima, fecha_proxima, estado, activa)
        _, nombre, equipo, descripcion, frecuencia_actual, _, fecha_proxima_actual, _, _ = fila

        form, body, cabeza_dos = make_form(ventana, "Editar Tarea", ancho=480, alto=440)
        body.columnconfigure(1, weight=1)

        e_nombre = make_entry(body, 0, "NOMBRE DE LA TAREA *")
        e_nombre.insert(0, nombre)
        e_equipo = make_entry(body, 1, "EQUIPO / ACTIVO")
        e_equipo.insert(0, equipo or "")
        frec_var, _ = make_combo(body, 2, "FRECUENCIA *",
                                 ["Semanal", "Mensual", "Trimestral", "Semestral", "Anual"])
        frec_var.set(frecuencia_actual)

        tk.Frame(body, bg=C.border, height=1).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(16, 0))
        lbl_aviso = tk.Label(body, text="", font=("Segoe UI", 9, "italic"),
                             fg=C.warning, bg=C.surface, wraplength=360, justify="left")
        lbl_aviso.grid(row=4, column=0, columnspan=2, sticky="w", pady=(6, 0))

        def _on_frec(*_):
            if frec_var.get() != frecuencia_actual:
                nueva = calcular_proxima(datetime.now().date().strftime("%Y-%m-%d"), frec_var.get())
                lbl_aviso.config(text=f"⚠️  Frecuencia cambiada — nueva próxima: {nueva.strftime('%d/%m/%Y')}")
            else:
                lbl_aviso.config(text="")
        frec_var.trace_add("write", _on_frec)

        def guardar():
            nueva_frec = frec_var.get()
            if not e_nombre.get().strip() or not nueva_frec:
                notificacion(form, "Nombre y frecuencia son obligatorios.", "Aviso", "#EF4444")
                return
            nueva_fecha = (
                calcular_proxima(datetime.now().date().strftime("%Y-%m-%d"), nueva_frec).strftime("%Y-%m-%d")
                if nueva_frec != frecuencia_actual else fecha_proxima_actual
            )
            try:
                actualizar_preventivo(item_id, e_nombre.get().strip(), e_equipo.get().strip(),
                                      descripcion, nueva_frec,
                                      datetime.now().date().strftime("%Y-%m-%d"),
                                      nueva_fecha, "Pendiente")
                form.destroy()
                cargar_tabla()
            except Exception as ex:
                notificacion(form, f"Error al guardar: {ex}", "Error", C.danger)

        btn_secundario(cabeza_dos, "Cancelar", form.destroy)
        btn_primario(cabeza_dos, "Guardar cambios", guardar)

    # ─── ELIMINAR ─────────────────────────────────────────────────────────────
    def eliminar_tarea():
        item = tree.selection()
        if not item:
            notificacion(ventana, "Selecciona una tarea para eliminar.", "Aviso", "#22C55E")
            return
        if confirmacion_aviso(ventana, "¿Quieres eliminar la tarea seleccionada?"):
            try:
                eliminar_preventivo_db(item[0])
                cargar_tabla()
            except Exception as ex:
                notificacion(ventana, f"Error al eliminar: {ex}", "Error", C.danger)

    # ─── CALENDARIO ───────────────────────────────────────────────────────────
    def abrir_calendario():
        cal_win = tk.Toplevel(ventana)
        cal_win.title("Calendario de Mantenimientos")
        cal_win.geometry("500x580")
        try:
            cal_win.iconbitmap(RUTA_LOGO)
        except tk.TclError:
            pass
        cal_win.configure(bg=C.bg)
        cal_win.resizable(False, False)

        hdr = tk.Frame(cal_win, bg=C.primary, height=50)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="📅  Calendario de Mantenimientos",
                 font=("Segoe UI", 11, "bold"), fg="white", bg=C.primary).pack(padx=16, pady=12)

        cal = Calendar(cal_win, selectmode="day", date_pattern="yyyy-mm-dd",
                       background=C.primary, foreground="white",
                       headersbackground="white", normalbackground=C.surface,
                       weekendbackground="#F0EEFF", othermonthbackground=C.bg,
                       font=("Segoe UI", 9))
        cal.pack(fill="both", expand=True, padx=16, pady=12)

        for fila in obtener_preventivos():
            id_, nombre, frecuencia, fecha_proxima, estado, activa = fila
            if not fecha_proxima or not activa:
                continue
            try:
                dt  = datetime.strptime(fecha_proxima, "%Y-%m-%d")
                tag = {"Vencido": "vencido", "Pendiente": "pendiente"}.get(estado, "completado")
                cal.calevent_create(dt, estado, tag)
            except ValueError:
                continue

        cal.tag_config("vencido",    background=C.danger,  foreground="white")
        cal.tag_config("pendiente",  background=C.warning, foreground="white")
        cal.tag_config("completado", background=C.success, foreground="white")

        leyenda = tk.Frame(cal_win, bg=C.bg)
        leyenda.pack(pady=(0, 12))
        for color, texto in [(C.danger, "Vencido"), (C.warning, "Pendiente"), (C.success, "Completado")]:
            tk.Label(leyenda, text=f"  {texto}  ", bg=color, fg="white",
                     font=("Segoe UI", 9, "bold"), padx=8, pady=4).pack(side="left", padx=6)

    # ─── COMPLETAR TAREA ──────────────────────────────────────────────────────
    def completar_tarea():
        item = tree.selection()
        if not item:
            notificacion(ventana, "Selecciona una tarea para completar.", "Aviso", "#22C55E")
            return
        item_id = item[0]

        fila = obtener_preventivo_por_id(item_id)
        if not fila:
            return
        _, nombre, equipo, descripcion, frecuencia, fecha_ultima, fecha_proxima_str, estado, activa = fila

        if activa == 0:
            notificacion(ventana, "No se puede completar una tarea inactiva.", "Aviso", "#22C55E")
            return
        if estado == "Completado":
            notificacion(ventana, "Esta tarea ya fue completada.", "Aviso", "#22C55E")
            return

        hoy       = datetime.now().date()
        siguiente = (avanzar_ciclo_hasta_futuro(fecha_proxima_str, frecuencia)
                     if fecha_proxima_str
                     else calcular_proxima(hoy.strftime("%Y-%m-%d"), frecuencia))

        try:
            completar_preventivo(item_id,
                                 hoy.strftime("%Y-%m-%d"),
                                 siguiente.strftime("%Y-%m-%d"))
            notificacion(ventana,
                         f"Próxima ejecución programada:\n📆  {siguiente.strftime('%d/%m/%Y')}",
                         "Tarea completada", "#22C55E")
            cargar_tabla()
            ventana.focus_force()
            ventana.lift()
        except Exception as ex:
            notificacion(ventana, f"Error al completar: {ex}", "Error", C.danger)

    # ─── TOGGLE ACTIVO ────────────────────────────────────────────────────────
    def toggle_activo(event):
        if tree.identify_column(event.x) != "#1":
            return
        item = tree.identify_row(event.y)
        if not item:
            return
        fila = obtener_preventivo_por_id(item)
        if not fila:
            return
        activa_actual = fila[8]
        try:
            cambiar_activa_preventivo(item, 0 if activa_actual == 1 else 1)
            cargar_tabla()
        except Exception as ex:
            notificacion(ventana, f"Error: {ex}", "Error", C.danger)

    tree.bind("<Button-1>", toggle_activo)

    # ─── DETALLE (doble clic) ─────────────────────────────────────────────────
    def ver_detalle(event):
        if tree.identify_column(event.x) == "#1":
            return
        item = tree.identify_row(event.y)
        if not item:
            return
        fila = obtener_preventivo_por_id(item)
        if not fila:
            return
        _, nombre, equipo, descripcion, frecuencia, fecha_ultima, fecha_proxima, estado, activa = fila

        det = tk.Toplevel(ventana)
        det.title("Detalle de Tarea")
        det.iconbitmap(RUTA_LOGO)
        det.geometry("480x420")
        det.resizable(False, False)
        det.configure(bg=C.bg)
        det.grab_set()

        hdr = tk.Frame(det, bg=C.primary, height=60)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="📋  Detalle de Tarea",
                 font=("Segoe UI", 12, "bold"),
                 fg="white", bg=C.primary).pack(side="left", padx=20, pady=16)

        card = tk.Frame(det, bg=C.surface,
                        highlightbackground=C.border, highlightthickness=1)
        card.pack(fill="both", expand=True, padx=20, pady=14)

        body = tk.Frame(card, bg=C.surface)
        body.pack(fill="both", expand=True, padx=24, pady=16)
        body.columnconfigure(1, weight=1)

        hoy = datetime.now().date()
        dias_msg   = "Sin fecha"
        color_dias = C.muted
        if fecha_proxima:
            try:
                dt   = datetime.strptime(fecha_proxima, "%Y-%m-%d").date()
                dias = (dt - hoy).days
                if   dias < 0:
                    dias_msg   = f"⚠️  Vencida hace {abs(dias)} días"
                    color_dias = C.danger
                elif dias == 0:
                    dias_msg   = "🔔  Vence HOY"
                    color_dias = C.warning
                else:
                    dias_msg   = f"📅  Faltan {dias} día(s)"
                    color_dias = C.success
            except ValueError:
                pass

        campos = [
            ("NOMBRE",       nombre,                           C.text),
            ("EQUIPO",       equipo or "—",                    C.text),
            ("FRECUENCIA",   frecuencia,                       C.text),
            ("ÚLTIMA VEZ",   fecha_ultima or "Nunca",          C.muted),
            ("PRÓXIMA",      fecha_proxima or "Sin fecha",     C.text),
            ("CUENTA ATRÁS", dias_msg,                        color_dias),
            ("ESTADO",       estado,                           C.text),
            ("ACTIVA",       "Sí" if activa == 1 else "No",
             C.success if activa == 1 else C.danger),
        ]

        for i, (label, valor, color) in enumerate(campos):
            tk.Label(body, text=label, font=("Segoe UI", 8, "bold"),
                     fg=C.muted, bg=C.surface).grid(row=i, column=0, sticky="w", pady=(6, 0), padx=(0, 16))
            tk.Label(body, text=valor, font=("Segoe UI", 10),
                     fg=color, bg=C.surface).grid(row=i, column=1, sticky="w", pady=(6, 0))

        foot = tk.Frame(card, bg=C.surface)
        foot.pack(fill="x", padx=24, pady=(0, 16))
        btn_accion(foot, "Cerrar", det.destroy, C.muted, C.grey_btn, lado="right")

    tree.bind("<Double-1>", ver_detalle)

    def salir():
        nav.ir_a("mantenimiento")

    # ─── FOOTER / BOTONES ─────────────────────────────────────────────────────
    footer = tk.Frame(ventana, bg=C.bg)
    footer.pack(fill="x", padx=20, pady=12)

    btn_accion(footer, "📅  Calendario",  abrir_calendario,  C.blue,    C.blue_dark)
    btn_accion(footer, "➕  Nueva tarea", nueva_tarea,        C.primary, C.primary_dark)
    btn_accion(footer, "✏️  Editar",      editar_tarea,       C.primary, C.primary_dark)
    btn_accion(footer, "🗑  Eliminar",    eliminar_tarea,     C.danger,  C.danger_dark)
    btn_accion(footer, "✅  Completar",   completar_tarea,    C.success, C.success_dark)
    btn_accion(footer, "←  Volver",      salir,    C.muted,   C.grey_btn, lado="right")

    cargar_tabla()
