import tkinter as tk
from datetime import datetime
from views.dialogs import confirmacion_aviso
from ui_helpers import C


def construir_menu(contenedor: tk.Frame, nav):
    empresa     = nav.empresa
    contenedor.configure(bg=C.bg)

    iconos = {
        "Inventario":    "📦",
        "Mantenimiento": "🔧",
        "Incidencias":   "⚠️",
        "Reportes":      "📊",
        "Configuración": "⚙️",
        "Salir":         "🚪",
    }
    descripciones = {
        "Inventario":    "Gestión de productos y stock",
        "Mantenimiento": "Preventivo y correctivo",
        "Incidencias":   "Registro y seguimiento",
        "Reportes":      "Análisis e informes",
        "Configuración": "Ajustes del sistema",
        "Salir":         "Cerrar aplicación",
    }
    opciones = [
        ("Inventario",    "inventario"),
        ("Mantenimiento", "mantenimiento"),
        ("Incidencias",   "incidencias"),
        ("Reportes",      "reportes"),
        ("Configuración", "configuracion"),
        ("Salir",         "salir"),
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
    tk.Label(emp_frame, text=empresa.nombre_empresa, font=("Segoe UI", 11, "bold"),
             fg="white", bg=C.sidebar, wraplength=180, justify="left").pack(anchor="w", pady=(2, 0))

    tk.Frame(sidebar, bg=C.sidebar_lt, height=1).pack(fill="x", padx=16)

    nav_frame = tk.Frame(sidebar, bg=C.sidebar)
    nav_frame.pack(fill="x", pady=(12, 0))
    tk.Label(nav_frame, text="MÓDULOS", font=("Segoe UI", 7, "bold"),
             fg="#7BAFD4", bg=C.sidebar).pack(anchor="w", padx=20, pady=(4, 8))

    for texto, ruta in opciones:
        if ruta == "salir":
            continue
        fila = tk.Frame(nav_frame, bg=C.sidebar, height=28)
        fila.pack(fill="x")
        tk.Label(fila, text=f"  {iconos[texto]}  {texto}",
                 font=("Segoe UI", 9), fg="#94B8D4", bg=C.sidebar, anchor="w").pack(fill="x", padx=12)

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
    tk.Label(cab, text="Menú Principal", font=("Segoe UI", 18, "bold"),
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

        if rut == "salir":
            if confirmacion_aviso(contenedor, "¿Seguro que quieres salir?"):
                nav.root.destroy()
        else:
            nav.ir_a(rut)

    cols = 3
    for i, (texto, ruta) in enumerate(opciones):
        row_i = i // cols
        col_i = i % cols

        card = tk.Frame(grid_area, bg=C.surface,
                        highlightbackground=C.border, highlightthickness=1,
                        cursor="hand2", width=200, height=130)
        card.grid(row=row_i, column=col_i, padx=10, pady=10, sticky="nsew")
        card.grid_propagate(False)

        lbl_icono  = tk.Label(card, text=iconos[texto], font=("Segoe UI", 26), bg=C.surface, fg=C.text)
        lbl_icono.place(relx=0.5, y=20, anchor="n")
        lbl_nombre = tk.Label(card, text=texto, font=("Segoe UI", 11, "bold"), bg=C.surface, fg=C.text)
        lbl_nombre.place(relx=0.5, y=76, anchor="n")
        lbl_desc   = tk.Label(card, text=descripciones[texto], font=("Segoe UI", 8), bg=C.surface, fg=C.muted)
        lbl_desc.place(relx=0.5, y=98, anchor="n")

        linea = None
        if ruta != "salir":
            linea = tk.Frame(card, bg=C.accent, height=3)
            linea.place(relx=0, rely=1.0, anchor="sw", relwidth=1.0)

        estado_cards[card] = {
            "selected": False,
            "lbl_icono": lbl_icono, "lbl_nombre": lbl_nombre,
            "lbl_desc": lbl_desc,   "linea": linea,
        }

        for widget in (card, lbl_icono, lbl_nombre, lbl_desc) + ((linea,) if linea else ()):
            widget.bind("<Button-1>", lambda e, r=ruta, c=card: seleccionar(r, c))
            widget.bind("<Enter>",    lambda e, c=card: _hover_enter(c))
            widget.bind("<Leave>",    lambda e, c=card: _hover_leave(c))

        grid_area.columnconfigure(col_i, weight=1)
        grid_area.rowconfigure(row_i, weight=1)
