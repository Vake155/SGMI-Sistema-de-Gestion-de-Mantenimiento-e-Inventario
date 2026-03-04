import tkinter as tk
from tkinter import ttk
from datetime import datetime
from database import (
    activo_que_mas_falla, activo_mas_tiempo_reparacion,
    productos_bajo_stock, total_mantenimientos_mes,
    incidencias_por_gravedad, incidencias_por_mes, incidencias_por_estado,
    preventivos_por_estado, preventivos_completados_por_mes,
    historial_todos_activos
)
from ui_helpers import C, btn_accion
from generador import (
    generar_pdf_bajo_stock,
    generar_pdf_incidencias,
    generar_pdf_preventivos,
    generar_pdf_historial_completo,
)
from views.dialogs import notificacion


def construir_reporte(contenedor: tk.Frame, nav):
    contenedor.configure(bg=C.bg)
    limite_stock = nav.limite_stock

    # ─── HEADER ───────────────────────────────────────────────────────────────
    header = tk.Frame(contenedor, bg=C.primary, height=60)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="📊  PANEL DE REPORTES",
             font=("Segoe UI", 15, "bold"), fg="white", bg=C.primary).pack(side="left", padx=24, pady=16)
    tk.Label(header, text=f"📅  {datetime.now().strftime('%d/%m/%Y')}",
             font=("Segoe UI", 9), fg="#7BAFD4", bg=C.primary).pack(side="right", padx=24)

    # ─── KPI CARDS GLOBALES ───────────────────────────────────────────────────
    kpi_area = tk.Frame(contenedor, bg=C.bg)
    kpi_area.pack(fill="x", padx=24, pady=(16, 0))

    activo_falla    = activo_que_mas_falla()
    activo_tiempo   = activo_mas_tiempo_reparacion()
    bajo_stock      = productos_bajo_stock(limite_stock)
    total_mes       = total_mantenimientos_mes()
    prev_estados    = dict(preventivos_por_estado())

    kpi_datos = [
        ("🔧", "Activo con más fallos",
         f"{activo_falla[0]}  ({activo_falla[1]} fallos)" if activo_falla else "—", C.warning),
        ("⏱", "Activo más tiempo en reparación",
         f"{activo_tiempo[0]}  ({activo_tiempo[1]} días)" if activo_tiempo else "—", C.blue),
        ("📅", "Mantenimientos este mes",   str(total_mes),          C.primary),
        ("🔴", "Preventivos vencidos",
         str(prev_estados.get("Vencido", 0)),   C.danger),
        ("📦", "Productos en stock crítico",
         str(len(bajo_stock)), C.danger if bajo_stock else C.success),
    ]

    for icono, titulo, valor, color in kpi_datos:
        card = tk.Frame(kpi_area, bg=C.surface,
                        highlightbackground=C.border, highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Frame(card, bg=color, height=4).pack(fill="x")
        inner = tk.Frame(card, bg=C.surface)
        inner.pack(fill="both", expand=True, padx=14, pady=10)
        tk.Label(inner, text=titulo, font=("Segoe UI", 7, "bold"),
                 fg=C.muted, bg=C.surface, anchor="w").pack(fill="x")
        tk.Label(inner, text=f"{icono}  {valor}", font=("Segoe UI", 10, "bold"),
                 fg=color, bg=C.surface, anchor="w",
                 wraplength=160, justify="left").pack(fill="x", pady=(4, 0))
    kpi_area.winfo_children()[-1].pack(side="left", fill="both", expand=True, padx=0)

    # ─── TABS ─────────────────────────────────────────────────────────────────
    style = ttk.Style()
    style.theme_use("default")
    style.configure("Rep.TNotebook",          background=C.bg,      borderwidth=0)
    style.configure("Rep.TNotebook.Tab",      background=C.surface, foreground=C.muted,
                    font=("Segoe UI", 9, "bold"), padding=[18, 8])
    style.map("Rep.TNotebook.Tab",
              background=[("selected", C.primary)],
              foreground=[("selected", "white")])

    nb = ttk.Notebook(contenedor, style="Rep.TNotebook")
    nb.pack(fill="both", expand=True, padx=24, pady=(14, 0))

    # ── helpers compartidos ───────────────────────────────────────────────────
    def _tab(titular):
        f = tk.Frame(nb, bg=C.bg)
        nb.add(f, text=titular)
        return f

    def _seccion_titulo(parent, texto):
        tk.Label(parent, text=texto, font=("Segoe UI", 8, "bold"),
                 fg=C.muted, bg=C.bg).pack(anchor="w", pady=(14, 4), padx=2)

    def _treeview(parent, columnas, anchos, altura=10, estilo="GEN.Treeview"):
        style.configure(estilo, background=C.surface, fieldbackground=C.surface,
                        rowheight=28, font=("Segoe UI", 9))
        style.configure(f"{estilo}.Heading", background=C.primary, foreground="white",
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map(f"{estilo}.Heading", background=[("active", C.primary_dark)])
        style.map(estilo, background=[("selected", "#D6E8F7")])
        frame = tk.Frame(parent, bg=C.bg)
        frame.pack(fill="both", expand=True, padx=2)
        tree = ttk.Treeview(frame, columns=columnas, show="headings",
                            height=altura, style=estilo)
        for col, ancho in zip(columnas, anchos):
            tree.heading(col, text=col)
            tree.column(col, width=ancho, anchor="center")
        tree.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        return tree

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 1 — STOCK CRÍTICO
    # ══════════════════════════════════════════════════════════════════════════
    tab_stock = _tab("📦  Stock Crítico")
    _seccion_titulo(tab_stock, "PRODUCTOS EN NIVEL CRÍTICO DE STOCK")

    if bajo_stock:
        tree_stock = _treeview(tab_stock,
                               ("Producto", "Stock Actual"),
                               (520, 120), altura=12, estilo="STK.Treeview")
        tree_stock.tag_configure("critico", foreground=C.danger, font=("Segoe UI", 9, "bold"))
        for p in bajo_stock:
            tree_stock.insert("", "end", values=p, tags=("critico",))
    else:
        tk.Label(tab_stock, text="✅  Todos los productos están por encima del nivel crítico",
                 font=("Segoe UI", 10), fg=C.success, bg=C.bg).pack(pady=40)

    footer_stock = tk.Frame(tab_stock, bg=C.bg)
    footer_stock.pack(fill="x", pady=10)
    btn_accion(footer_stock, "🖨  Exportar PDF",
               lambda: notificacion(contenedor, "PDF generado correctamente.", "Exportación completada", C.success)
               if generar_pdf_bajo_stock(contenedor.winfo_toplevel(), bajo_stock) else None,
               C.primary, C.primary_dark)

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 2 — INCIDENCIAS
    # ══════════════════════════════════════════════════════════════════════════
    tab_inc = _tab("⚠️  Incidencias")

    inc_gravedad = incidencias_por_gravedad()
    inc_estado   = incidencias_por_estado()
    inc_mes      = incidencias_por_mes(6)

    # Fila de resumen por gravedad
    resumen_frame = tk.Frame(tab_inc, bg=C.bg)
    resumen_frame.pack(fill="x", pady=(14, 0))
    colores_grav = {"Muy Grave": C.danger, "Grave": C.warning, "Leve": C.blue}
    for grav, total in inc_gravedad:
        color = colores_grav.get(grav, C.muted)
        card = tk.Frame(resumen_frame, bg=C.surface,
                        highlightbackground=color, highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Frame(card, bg=color, height=3).pack(fill="x")
        inner = tk.Frame(card, bg=C.surface)
        inner.pack(padx=16, pady=10)
        tk.Label(inner, text=str(total), font=("Segoe UI", 32, "bold"),
                 fg=color, bg=C.surface).pack()
        tk.Label(inner, text=grav, font=("Segoe UI", 8, "bold"),
                 fg=C.muted, bg=C.surface).pack()
    if resumen_frame.winfo_children():
        resumen_frame.winfo_children()[-1].pack(side="left", fill="both", expand=True, padx=0)

    # Tabla por estado
    _seccion_titulo(tab_inc, "DISTRIBUCIÓN POR ESTADO")
    tree_inc_estado = _treeview(tab_inc, ("Estado", "Total"),
                                (400, 200), altura=4, estilo="IES.Treeview")
    colores_estado = {"Resuelta": C.success, "Abierta": C.danger,
                      "En Proceso": C.warning, "Esperando Repuesto": C.blue}
    for estado, total in inc_estado:
        color = colores_estado.get(estado, C.muted)
        tree_inc_estado.insert("", "end", values=(estado, total),
                               tags=(estado,))
        tree_inc_estado.tag_configure(estado, foreground=color)

    # Tabla por mes
    _seccion_titulo(tab_inc, "INCIDENCIAS POR MES (últimos 6 meses)")
    tree_inc_mes = _treeview(tab_inc, ("Mes", "Total incidencias"),
                             (300, 300), altura=6, estilo="IME.Treeview")
    for mes, total in inc_mes:
        tree_inc_mes.insert("", "end", values=(mes, total))

    footer_inc = tk.Frame(tab_inc, bg=C.bg)
    footer_inc.pack(fill="x", pady=10)
    btn_accion(footer_inc, "🖨  Exportar PDF",
               lambda: notificacion(contenedor, "PDF generado correctamente.", "Exportación completada", C.success)
               if generar_pdf_incidencias(contenedor.winfo_toplevel(), inc_gravedad, inc_estado, inc_mes) else None,
               C.primary, C.primary_dark)

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 3 — PREVENTIVOS
    # ══════════════════════════════════════════════════════════════════════════
    tab_prev = _tab("🛡️  Preventivos")

    prev_por_estado    = preventivos_por_estado()
    prev_por_mes       = preventivos_completados_por_mes(6)

    # Resumen de estados
    resumen_prev = tk.Frame(tab_prev, bg=C.bg)
    resumen_prev.pack(fill="x", pady=(14, 0))
    colores_prev = {"Vencido": C.danger, "Pendiente": C.warning, "Completado": C.success}
    for estado, total in prev_por_estado:
        color = colores_prev.get(estado, C.muted)
        card = tk.Frame(resumen_prev, bg=C.surface,
                        highlightbackground=color, highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Frame(card, bg=color, height=3).pack(fill="x")
        inner = tk.Frame(card, bg=C.surface)
        inner.pack(padx=16, pady=10)
        tk.Label(inner, text=str(total), font=("Segoe UI", 32, "bold"),
                 fg=color, bg=C.surface).pack()
        tk.Label(inner, text=estado, font=("Segoe UI", 8, "bold"),
                 fg=C.muted, bg=C.surface).pack()
    if resumen_prev.winfo_children():
        resumen_prev.winfo_children()[-1].pack(side="left", fill="both", expand=True, padx=0)

    # Tabla completados vs vencidos por mes
    _seccion_titulo(tab_prev, "COMPLETADOS VS VENCIDOS POR MES (últimos 6 meses)")
    tree_prev_mes = _treeview(tab_prev,
                              ("Mes", "Completados", "Vencidos"),
                              (250, 200, 200), altura=8, estilo="PME.Treeview")
    tree_prev_mes.tag_configure("hay_vencidos", foreground=C.danger)
    for fila in prev_por_mes:
        mes, completados, vencidos = fila
        tag = "hay_vencidos" if vencidos > 0 else ""
        tree_prev_mes.insert("", "end", values=(mes, completados, vencidos), tags=(tag,))

    footer_prev = tk.Frame(tab_prev, bg=C.bg)
    footer_prev.pack(fill="x", pady=10)
    btn_accion(footer_prev, "🖨  Exportar PDF",
               lambda: notificacion(contenedor, "PDF generado correctamente.", "Exportación completada", C.success)
               if generar_pdf_preventivos(contenedor.winfo_toplevel(), prev_por_estado, prev_por_mes) else None,
               C.primary, C.primary_dark)

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 4 — HISTORIAL CORRECTIVO COMPLETO
    # ══════════════════════════════════════════════════════════════════════════
    tab_hist = _tab("📋  Historial Correctivo")

    historial = historial_todos_activos()

    _seccion_titulo(tab_hist, f"TODAS LAS INTERVENCIONES CORRECTIVAS  ({len(historial)} registros)")

    # Filtro por activo
    filtro_frame = tk.Frame(tab_hist, bg=C.bg)
    filtro_frame.pack(fill="x", pady=(0, 6))
    tk.Label(filtro_frame, text="🔍  Filtrar por activo:",
             font=("Segoe UI", 9), fg=C.muted, bg=C.bg).pack(side="left", padx=(2, 8))
    entry_filtro = tk.Entry(filtro_frame, font=("Segoe UI", 10),
                            bg=C.surface, fg=C.text, relief="flat", bd=0,
                            highlightthickness=1, highlightbackground=C.border,
                            highlightcolor=C.primary_lt, insertbackground=C.primary, width=30)
    entry_filtro.pack(side="left", ipady=5)

    tree_hist = _treeview(tab_hist,
                          ("Activo", "Fecha Inicio", "Fecha Fin", "Descripción", "Productos"),
                          (160, 100, 100, 280, 180), altura=12, estilo="HCO.Treeview")
    tree_hist.column("Descripción", anchor="w")
    tree_hist.column("Productos",   anchor="w")

    def cargar_historial(filtro=""):
        tree_hist.delete(*tree_hist.get_children())
        for FILA in historial:
            if filtro and filtro.lower() not in FILA[0].lower():
                continue
            tree_hist.insert("", "end", values=FILA)

    entry_filtro.bind("<KeyRelease>", lambda e: cargar_historial(entry_filtro.get()))
    cargar_historial()

    footer_hist = tk.Frame(tab_hist, bg=C.bg)
    footer_hist.pack(fill="x", pady=10)
    btn_accion(footer_hist, "🖨  Exportar PDF",
               lambda: notificacion(contenedor, "PDF generado correctamente.", "Exportación completada", C.success)
               if generar_pdf_historial_completo(contenedor.winfo_toplevel(), historial) else None,
               C.primary, C.primary_dark)

    # ─── FOOTER GLOBAL ────────────────────────────────────────────────────────
    footer_global = tk.Frame(contenedor, bg=C.bg)
    footer_global.pack(fill="x", padx=24, pady=(4, 12))
    btn_accion(footer_global, "←  Cerrar", lambda: nav.ir_a("menu"), C.muted, C.grey_btn)
