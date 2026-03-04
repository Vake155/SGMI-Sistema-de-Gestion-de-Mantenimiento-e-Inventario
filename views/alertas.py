"""
Panel de alertas — diseño industrial dark dashboard.
Revisa tres categorías críticas al arrancar:
  1. Mantenimientos preventivos vencidos o próximos (≤ 7 días)
  2. Productos por debajo del stock crítico
  3. Incidencias abiertas sin personal asignado
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime, date
from database import obtener_preventivos, productos_bajo_stock, obtener_incidencias

# ── Paleta Dark Corporativa ───────────────────────────────────────────────────
_BG        = "#0D1B2A"
_PANEL     = "#132336"
_BORDER    = "#1E3A5F"
_TEXT      = "#E6EDF3"
_MUTED     = "#7BAFD4"
_RED       = "#EF4444"
_RED_DIM   = "#2A0F14"
_AMBER     = "#F59E0B"
_AMBER_DIM = "#2D1F07"
_BLUE      = "#2A7FC1"
_BLUE_DIM  = "#0F2A44"
_GREEN     = "#22C55E"
_GREEN_DIM = "#0D2A15"


# ─── CONSULTA DE ALERTAS ──────────────────────────────────────────────────────

def _recopilar_alertas(limite_stock: int) -> dict:
    hoy = date.today()

    alertas_preventivos = []
    for fila in obtener_preventivos():
        id_, nombre, frecuencia, fecha_proxima, estado, activa = fila
        if not activa:
            continue
        if estado == "Vencido":
            alertas_preventivos.append({
                "nombre": nombre, "fecha": fecha_proxima or "—",
                "tipo": "vencido", "label": "VENCIDO",
            })
        elif estado == "Pendiente" and fecha_proxima:
            try:
                dias = (datetime.strptime(fecha_proxima, "%Y-%m-%d").date() - hoy).days
                if 0 <= dias <= 7:
                    alertas_preventivos.append({
                        "nombre": nombre, "fecha": fecha_proxima,
                        "tipo": "proximo",
                        "label": f"en {dias} día{'s' if dias != 1 else ''}",
                    })
            except ValueError:
                pass

    alertas_stock = [
        {"nombre": nombre, "cantidad": cantidad}
        for nombre, cantidad, descripcion, codigo_barras in productos_bajo_stock(limite_stock)
    ]

    alertas_incidencias = []
    for fila in obtener_incidencias():
        id_, nombre, gravedad, desc, fecha, estado, personal = fila
        if estado != "Resuelta" and not (personal or "").strip():
            alertas_incidencias.append({
                "nombre": nombre, "gravedad": gravedad, "estado": estado,
            })

    return {
        "preventivos": alertas_preventivos,
        "stock":       alertas_stock,
        "incidencias": alertas_incidencias,
    }


def hay_alertas(limite_stock: int) -> bool:
    datos = _recopilar_alertas(limite_stock)
    return any(datos[k] for k in datos)


# ─── CONSTRUCTOR DE VISTA ────────────────────────────────────────────────────

def construir_alertas(contenedor: tk.Frame, nav):
    alertas = _recopilar_alertas(nav.limite_stock)
    total   = sum(len(alertas[k]) for k in alertas)
    hay     = total > 0

    contenedor.configure(bg=_BG)

    # ── BARRA SUPERIOR ────────────────────────────────────────────────────────
    topbar = tk.Frame(contenedor, bg=_PANEL, height=64)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)

    tk.Frame(contenedor, bg=_RED if hay else _GREEN, height=3).place(x=0, y=0, relwidth=1)

    izq = tk.Frame(topbar, bg=_PANEL)
    izq.pack(side="left", padx=24, fill="y")

    pulso_color = _RED if hay else _GREEN
    pulso = tk.Label(izq, text="●", font=("Segoe UI", 20), fg=pulso_color, bg=_PANEL)
    pulso.pack(side="left", padx=(0, 12))

    tk.Label(izq, text="PANEL DE ALERTAS DEL SISTEMA",
             font=("Segoe UI", 13, "bold"), fg=_TEXT, bg=_PANEL).pack(side="left", pady=20)
    tk.Label(izq, text="  /  SGMI",
             font=("Segoe UI", 11), fg=_MUTED, bg=_PANEL).pack(side="left", pady=20)

    der = tk.Frame(topbar, bg=_PANEL)
    der.pack(side="right", padx=24, fill="y")

    lbl_hora  = tk.Label(der, font=("Segoe UI", 16, "bold"), fg=_TEXT, bg=_PANEL)
    lbl_hora.pack(anchor="e", pady=(10, 0))
    lbl_fecha = tk.Label(der, font=("Segoe UI", 7), fg=_MUTED, bg=_PANEL)
    lbl_fecha.pack(anchor="e")

    def actualizar_reloj():
        if not contenedor.winfo_exists():
            return
        ahora = datetime.now()
        lbl_hora.config(text=ahora.strftime("%H:%M:%S"))
        lbl_fecha.config(text=ahora.strftime("%A  ·  %d %b %Y").upper())
        contenedor.after(1000, actualizar_reloj)

    actualizar_reloj()

    # ── BANNER ────────────────────────────────────────────────────────────────
    banner_bg = _RED_DIM if hay else _GREEN_DIM
    banner_fg = _RED     if hay else _GREEN
    banner = tk.Frame(contenedor, bg=banner_bg, height=52)
    banner.pack(fill="x")
    banner.pack_propagate(False)
    msg = (f"  🚨  Se han detectado {total} alerta{'s' if total != 1 else ''} que requieren atención"
           if hay else "  ✅  Sistema operativo — sin alertas activas")
    tk.Label(banner, text=msg, font=("Segoe UI", 11, "bold"),
             fg=banner_fg, bg=banner_bg).pack(side="left", padx=20, pady=14)

    # ── KPI CARDS ─────────────────────────────────────────────────────────────
    kpi_row = tk.Frame(contenedor, bg=_BG)
    kpi_row.pack(fill="x", padx=24, pady=(20, 0))

    def _kpi_card(parent, icono, numero, subtitulo, color, bg_dim):
        card = tk.Frame(parent, bg=bg_dim, highlightbackground=color, highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=(0, 14))
        tk.Frame(card, bg=color, width=4).pack(side="left", fill="y")
        inner = tk.Frame(card, bg=bg_dim)
        inner.pack(side="left", fill="both", expand=True, padx=18, pady=16)
        tk.Label(inner, text=str(numero), font=("Segoe UI", 42, "bold"),
                 fg=color if numero > 0 else _MUTED, bg=bg_dim).pack(anchor="w")
        fila_sub = tk.Frame(inner, bg=bg_dim)
        fila_sub.pack(anchor="w", pady=(2, 0))
        tk.Label(fila_sub, text=icono, font=("Segoe UI", 13),
                 fg=color if numero > 0 else _MUTED, bg=bg_dim).pack(side="left")
        tk.Label(fila_sub, text=f"  {subtitulo}", font=("Segoe UI", 9),
                 fg=_MUTED, bg=bg_dim).pack(side="left")

    _kpi_card(kpi_row, "🔧", len(alertas["preventivos"]), "Mantenimientos vencidos / próximos", _RED,   _RED_DIM)
    _kpi_card(kpi_row, "📦", len(alertas["stock"]),       "Productos en stock crítico",          _AMBER, _AMBER_DIM)
    _kpi_card(kpi_row, "⚠️",  len(alertas["incidencias"]), "Incidencias sin asignar",             _BLUE,  _BLUE_DIM)
    kpi_row.winfo_children()[-1].pack(side="left", fill="both", expand=True, padx=0)

    # ── CUERPO SCROLLEABLE ────────────────────────────────────────────────────
    outer  = tk.Frame(contenedor, bg=_BG)
    outer.pack(fill="both", expand=True, padx=24, pady=20)

    canvas    = tk.Canvas(outer, bg=_BG, highlightthickness=0)
    scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)

    scroll_frame = tk.Frame(canvas, bg=_BG)
    scroll_frame.bind("<Configure>",
                      lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    def _scroll(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
    canvas.bind_all("<MouseWheel>", _scroll)

    # ── BLOQUES ───────────────────────────────────────────────────────────────
    def _bloque(parent, titulo, subtitulo, icono, color, items, render_fn):
        bloque = tk.Frame(parent, bg=_BG)
        bloque.pack(fill="x", pady=(0, 16))

        cab = tk.Frame(bloque, bg=_PANEL, highlightbackground=_BORDER, highlightthickness=1)
        cab.pack(fill="x")
        tk.Frame(cab, bg=color, width=5).pack(side="left", fill="y")
        cab_inner = tk.Frame(cab, bg=_PANEL)
        cab_inner.pack(side="left", fill="both", expand=True, padx=16, pady=12)
        fila_titulo = tk.Frame(cab_inner, bg=_PANEL)
        fila_titulo.pack(anchor="w")
        tk.Label(fila_titulo, text=icono, font=("Segoe UI", 14), fg=color, bg=_PANEL).pack(side="left")
        tk.Label(fila_titulo, text=f"  {titulo}", font=("Segoe UI", 11, "bold"),
                 fg=_TEXT, bg=_PANEL).pack(side="left")
        tk.Label(cab_inner, text=subtitulo, font=("Segoe UI", 8), fg=_MUTED, bg=_PANEL).pack(anchor="w", pady=(2, 0))
        n = len(items)
        tk.Label(cab, text=f"  {n}  ", font=("Segoe UI", 11, "bold"),
                 fg="white" if n > 0 else _MUTED,
                 bg=color if n > 0 else _BORDER,
                 padx=4, pady=2).pack(side="right", padx=16)

        cuerpo = tk.Frame(bloque, bg=_PANEL, highlightbackground=_BORDER, highlightthickness=1)
        cuerpo.pack(fill="x")
        tk.Frame(cuerpo, bg=color, width=5).pack(side="left", fill="y")
        content = tk.Frame(cuerpo, bg=_PANEL)
        content.pack(side="left", fill="both", expand=True)

        if not items:
            fila_ok = tk.Frame(content, bg=_GREEN_DIM)
            fila_ok.pack(fill="x", padx=2, pady=2)
            tk.Label(fila_ok, text="  ✅  Sin alertas en esta categoría",
                     font=("Segoe UI", 9, "italic"), fg=_GREEN, bg=_GREEN_DIM).pack(anchor="w", padx=16, pady=12)
        else:
            render_fn(content, items)

    def _render_preventivos(parent, items):
        hdr = tk.Frame(parent, bg="#1C1F26")
        hdr.pack(fill="x", padx=2, pady=(2, 0))
        for txt, expand, anc in [("TAREA DE MANTENIMIENTO", True, "w"),
                                   ("FECHA PRÓXIMA", False, "center"),
                                   ("ESTADO", False, "center")]:
            tk.Label(hdr, text=txt, font=("Segoe UI", 7, "bold"),
                     fg=_MUTED, bg="#1C1F26", anchor=anc).pack(
                side="left", fill="x", expand=expand, padx=14, pady=8)
        for a in items:
            row_bg    = _RED_DIM if a["tipo"] == "vencido" else "#1A1A2A"
            fila      = tk.Frame(parent, bg=row_bg, highlightbackground=_BORDER, highlightthickness=1)
            fila.pack(fill="x", padx=2, pady=1)
            dot_color = _RED if a["tipo"] == "vencido" else _AMBER
            tk.Label(fila, text="●", font=("Segoe UI", 10), fg=dot_color, bg=row_bg).pack(side="left", padx=(14, 6), pady=10)
            tk.Label(fila, text=a["nombre"], font=("Segoe UI", 9), fg=_TEXT, bg=row_bg, anchor="w").pack(side="left", fill="x", expand=True, pady=10)
            tk.Label(fila, text=a["fecha"], font=("Segoe UI", 9), fg=_MUTED, bg=row_bg, width=14, anchor="center").pack(side="left", pady=10)
            lbl_color = _RED if a["tipo"] == "vencido" else _AMBER
            lbl_bg    = _RED_DIM if a["tipo"] == "vencido" else _AMBER_DIM
            tk.Label(fila, text=f"  {a['label'].upper()}  ", font=("Segoe UI", 8, "bold"),
                     fg=lbl_color, bg=lbl_bg, padx=4).pack(side="right", padx=16, pady=8)
        tk.Frame(parent, bg=_BORDER, height=1).pack(fill="x", padx=2)

    def _render_stock(parent, items):
        hdr = tk.Frame(parent, bg="#1C1F26")
        hdr.pack(fill="x", padx=2, pady=(2, 0))
        for txt, expand in [("PRODUCTO", True), ("STOCK ACTUAL", False)]:
            tk.Label(hdr, text=txt, font=("Segoe UI", 7, "bold"),
                     fg=_MUTED, bg="#1C1F26",
                     anchor="w" if expand else "center").pack(
                side="left", fill="x", expand=expand, padx=14, pady=8)
        for a in items:
            fila = tk.Frame(parent, bg=_AMBER_DIM, highlightbackground=_BORDER, highlightthickness=1)
            fila.pack(fill="x", padx=2, pady=1)
            tk.Label(fila, text="📦", font=("Segoe UI", 11), bg=_AMBER_DIM).pack(side="left", padx=(14, 8), pady=10)
            tk.Label(fila, text=a["nombre"], font=("Segoe UI", 9), fg=_TEXT, bg=_AMBER_DIM, anchor="w").pack(side="left", fill="x", expand=True, pady=10)
            cantidad    = a["cantidad"]
            barra_frame = tk.Frame(fila, bg=_AMBER_DIM)
            barra_frame.pack(side="right", padx=16, pady=10)
            tk.Label(barra_frame, text=f"{cantidad} uds.", font=("Segoe UI", 10, "bold"),
                     fg=_RED if cantidad == 0 else _AMBER, bg=_AMBER_DIM).pack(side="right", padx=(8, 0))
            bar_outer = tk.Frame(barra_frame, bg=_BORDER, width=80, height=6)
            bar_outer.pack(side="right")
            bar_outer.pack_propagate(False)
            fill_pct  = min(cantidad / 10, 1.0)
            tk.Frame(bar_outer, bg=_RED if fill_pct < 0.2 else _AMBER, height=6).place(
                x=0, y=0, relwidth=fill_pct, height=6)
        tk.Frame(parent, bg=_BORDER, height=1).pack(fill="x", padx=2)

    def _render_incidencias(parent, items):
        hdr = tk.Frame(parent, bg="#1C1F26")
        hdr.pack(fill="x", padx=2, pady=(2, 0))
        for txt, expand in [("INCIDENCIA", True), ("GRAVEDAD", False), ("ESTADO", False)]:
            tk.Label(hdr, text=txt, font=("Segoe UI", 7, "bold"),
                     fg=_MUTED, bg="#1C1F26",
                     anchor="w" if expand else "center").pack(
                side="left", fill="x", expand=expand, padx=14, pady=8)
        gravedad_cfg = {
            "Muy Grave": (_RED,   _RED_DIM,   "🔴"),
            "Grave":     (_AMBER, _AMBER_DIM, "🟡"),
            "Leve":      (_BLUE,  _BLUE_DIM,  "🔵"),
        }
        for a in items:
            color, dim, dot = gravedad_cfg.get(a["gravedad"], (_MUTED, _PANEL, "⚪"))
            fila = tk.Frame(parent, bg=dim, highlightbackground=_BORDER, highlightthickness=1)
            fila.pack(fill="x", padx=2, pady=1)
            tk.Label(fila, text=dot, font=("Segoe UI", 11), bg=dim).pack(side="left", padx=(14, 8), pady=10)
            tk.Label(fila, text=a["nombre"], font=("Segoe UI", 9), fg=_TEXT, bg=dim, anchor="w").pack(side="left", fill="x", expand=True, pady=10)
            tk.Label(fila, text=f"  {a['gravedad'].upper()}  ", font=("Segoe UI", 8, "bold"),
                     fg=color, bg=_PANEL, padx=4).pack(side="right", padx=(0, 8), pady=8)
            tk.Label(fila, text=f"  {a['estado'].upper()}  ", font=("Segoe UI", 8, "bold"),
                     fg=_BLUE, bg=_BLUE_DIM, padx=4).pack(side="right", padx=(0, 4), pady=8)
        tk.Frame(parent, bg=_BORDER, height=1).pack(fill="x", padx=2)

    _bloque(scroll_frame, "Mantenimientos Preventivos",
            "Tareas vencidas o que vencen en los próximos 7 días",
            "🔧", _RED, alertas["preventivos"], _render_preventivos)
    _bloque(scroll_frame, "Stock Crítico",
            f"Productos en o por debajo del límite configurado ({nav.limite_stock} uds.)",
            "📦", _AMBER, alertas["stock"], _render_stock)
    _bloque(scroll_frame, "Incidencias Sin Asignar",
            "Incidencias abiertas o en proceso sin personal asignado",
            "⚠️", _BLUE, alertas["incidencias"], _render_incidencias)

    # ── FOOTER ────────────────────────────────────────────────────────────────
    footer = tk.Frame(contenedor, bg=_PANEL,
                      highlightbackground=_BORDER, highlightthickness=1, height=60)
    footer.pack(fill="x", side="bottom")
    footer.pack_propagate(False)

    tk.Label(footer, text="SGMI  ·  Sistema de Gestión de Mantenimiento Industrial",
             font=("Segoe UI", 8), fg=_MUTED, bg=_PANEL).pack(side="left", padx=24, pady=20)

    def _continuar():
        canvas.unbind_all("<MouseWheel>")
        nav.ir_a("menu", push_historial=False)

    btn_color    = _RED   if hay else _GREEN
    btn_color_dk = "#C03A33" if hay else "#2D8B3D"
    btn = tk.Button(footer, text="▶   CONTINUAR AL SISTEMA", command=_continuar,
                    font=("Segoe UI", 10, "bold"), fg="white", bg=btn_color,
                    activebackground=btn_color_dk, activeforeground="white",
                    relief="flat", cursor="hand2", padx=28, pady=10)
    btn.pack(side="right", padx=24, pady=10)
    btn.bind("<Enter>", lambda e: btn.config(bg=btn_color_dk))
    btn.bind("<Leave>", lambda e: btn.config(bg=btn_color))

    # Animación pulso
    _estado = [True]
    def _animar():
        if not contenedor.winfo_exists():
            return
        pulso.config(fg=pulso_color if _estado[0] else _PANEL)
        _estado[0] = not _estado[0]
        contenedor.after(700, _animar)
    _animar()
