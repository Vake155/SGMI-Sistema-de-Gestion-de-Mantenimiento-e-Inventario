import tkinter as tk
from datetime import datetime
from ui_helpers import C


def construir_mantenimiento(contenedor: tk.Frame, nav):
    nombre_empresa = nav.empresa.nombre_empresa
    contenedor.configure(bg=C.bg)

    iconos = {
        "Inventario de Activos/Equipos": "🔩",
        "Mantenimiento Preventivo":      "📅",
        "Mantenimiento Correctivo":      "🔧",
        "Historial de Mantenimiento":    "📋",
        "Volver al menú principal":      "🚪",
    }
    descripciones = {
        "Inventario de Activos/Equipos": "Registro de máquinas y equipos",
        "Mantenimiento Preventivo":      "Planificación y seguimiento",
        "Mantenimiento Correctivo":      "Reparaciones e incidencias",
        "Historial de Mantenimiento":    "Registro histórico completo",
        "Volver al menú principal":      "Volver al menú",
    }
    opciones = [
        ("Inventario de Activos/Equipos", "activos"),
        ("Mantenimiento Preventivo",      "mantenimiento_preventivo"),
        ("Mantenimiento Correctivo",      "mantenimiento_correctivo"),
        ("Historial de Mantenimiento",    "historial"),
        ("Volver al menú principal",      "menu"),
    ]

    # ─── SIDEBAR ──────────────────────────────────────────────────────────────
    sidebar = tk.Frame(contenedor, bg=C.sidebar, width=240)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    logo_frame = tk.Frame(sidebar, bg=C.sidebar_dark, height=100)
    logo_frame.pack(fill="x")
    logo_frame.pack_propagate(False)
    tk.Label(logo_frame, text="SGMI", font=("Segoe UI", 26, "bold"),
             fg="white", bg=C.sidebar_dark).pack(pady=(22, 2))
    tk.Label(logo_frame, text="Sistema de Gestión", font=("Segoe UI", 8),
             fg="#7BAFD4", bg=C.sidebar_dark).pack()

    tk.Frame(sidebar, bg=C.sidebar_lt, height=1).pack(fill="x")
    emp_frame = tk.Frame(sidebar, bg=C.sidebar, pady=18)
    emp_frame.pack(fill="x", padx=16)
    tk.Label(emp_frame, text="EMPRESA", font=("Segoe UI", 7, "bold"),
             fg="#7BAFD4", bg=C.sidebar).pack(anchor="w")
    tk.Label(emp_frame, text=nombre_empresa, font=("Segoe UI", 11, "bold"),
             fg="white", bg=C.sidebar, wraplength=180, justify="left").pack(anchor="w", pady=(2, 0))
    tk.Frame(sidebar, bg=C.sidebar_lt, height=1).pack(fill="x", padx=16)

    nav_frame = tk.Frame(sidebar, bg=C.sidebar)
    nav_frame.pack(fill="x", pady=(12, 0))
    tk.Label(nav_frame, text="MÓDULOS", font=("Segoe UI", 7, "bold"),
             fg="#7BAFD4", bg=C.sidebar).pack(anchor="w", padx=20, pady=(4, 8))
    for txt, _ in opciones:
        if _ == "menu":
            continue
        fila = tk.Frame(nav_frame, bg=C.sidebar, height=28)
        fila.pack(fill="x")
        tk.Label(fila, text=f"  {iconos[txt]}  {txt}", font=("Segoe UI", 9),
                 fg="#94B8D4", bg=C.sidebar, anchor="w").pack(fill="x", padx=12)

    tk.Frame(sidebar, bg=C.sidebar_lt, height=1).pack(fill="x", side="bottom")
    pie = tk.Frame(sidebar, bg=C.sidebar, height=44)
    pie.pack(fill="x", side="bottom")
    pie.pack_propagate(False)
    tk.Label(pie, text=f"📅  {datetime.now().strftime('%d/%m/%Y')}",
             font=("Segoe UI", 8), fg="#7BAFD4", bg=C.sidebar).pack(pady=13)

    # ─── ÁREA PRINCIPAL ───────────────────────────────────────────────────────
    main_area = tk.Frame(contenedor, bg=C.bg)
    main_area.pack(expand=True, fill="both")

    cab = tk.Frame(main_area, bg=C.surface,
                   highlightbackground=C.border, highlightthickness=1, height=70)
    cab.pack(fill="x")
    cab.pack_propagate(False)
    tk.Label(cab, text="Mantenimiento", font=("Segoe UI", 18, "bold"),
             fg=C.text, bg=C.surface).pack(side="left", padx=28, pady=20)
    tk.Label(cab, text="Selecciona un módulo para continuar", font=("Segoe UI", 9),
             fg=C.muted, bg=C.surface).pack(side="left", pady=25)

    grid_area = tk.Frame(main_area, bg=C.bg)
    grid_area.pack(expand=True, fill="both", padx=32, pady=24)

    estado_cards = {}

    def _pintar_card(carta, bg, borde):
        info = estado_cards[carta]
        carta.config(bg=bg, highlightbackground=borde)
        info["lbl_icono"].config(bg=bg)
        info["lbl_nombre"].config(bg=bg)
        info["lbl_desc"].config(bg=bg)

    def _hover_enter(carta):
        if estado_cards[carta]["selected"]:
            return
        _pintar_card(carta, C.card_hover, C.accent)

    def _hover_leave(carta):
        if estado_cards[carta]["selected"]:
            return
        _pintar_card(carta, C.surface, C.border)

    def seleccionar(rut, carta):
        for c, info in estado_cards.items():
            info["selected"] = False
            _pintar_card(c, C.surface, C.border)
        estado_cards[carta]["selected"] = True
        nav.ir_a(rut)

    posiciones = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1)]
    spacer = tk.Frame(grid_area, bg=C.bg)
    spacer.grid(row=1, column=2, sticky="nsew")

    for i, (texto, ruta) in enumerate(opciones):
        row_i, col_i = posiciones[i]
        card = tk.Frame(grid_area, bg=C.surface,
                        highlightbackground=C.border, highlightthickness=1,
                        cursor="hand2", width=200, height=160)
        card.grid(row=row_i, column=col_i, padx=10, pady=10, sticky="nsew")
        card.grid_propagate(False)

        lbl_icono  = tk.Label(card, text=iconos[texto], font=("Segoe UI", 26), bg=C.surface, fg=C.text)
        lbl_icono.place(relx=0.5, y=18, anchor="n")
        lbl_nombre = tk.Label(card, text=texto, font=("Segoe UI", 10, "bold"),
                              bg=C.surface, fg=C.text, wraplength=170, justify="center")
        lbl_nombre.place(relx=0.5, y=76, anchor="n")
        lbl_desc   = tk.Label(card, text=descripciones[texto], font=("Segoe UI", 8),
                              bg=C.surface, fg=C.muted, wraplength=170, justify="center")
        lbl_desc.place(relx=0.5, y=118, anchor="n")

        linea = None
        if ruta != "menu":
            linea = tk.Frame(card, bg=C.accent, height=3)
            linea.place(relx=0, rely=1.0, anchor="sw", relwidth=1.0)

        estado_cards[card] = {
            "selected": False, "lbl_icono": lbl_icono,
            "lbl_nombre": lbl_nombre, "lbl_desc": lbl_desc, "linea": linea,
        }
        for widget in (card, lbl_icono, lbl_nombre, lbl_desc) + ((linea,) if linea else ()):
            widget.bind("<Button-1>", lambda e, r=ruta, c=card: seleccionar(r, c))
            widget.bind("<Enter>",    lambda e, c=card: _hover_enter(c))
            widget.bind("<Leave>",    lambda e, c=card: _hover_leave(c))

        grid_area.columnconfigure(col_i, weight=1, uniform="col")
        grid_area.rowconfigure(row_i,    weight=1, uniform="row")
