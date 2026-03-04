import tkinter as tk

from ui_helpers import RUTA_LOGO


def inicio() -> str | None:
    resultado = {"nombre": None}

    ventana = tk.Tk()
    ventana.withdraw()
    ventana.iconbitmap(RUTA_LOGO)
    ventana.attributes("-fullscreen", True)
    ventana.title("SGMI - Sistema de Gestión")
    ventana.configure(bg="#0D1B2A")
    ventana.deiconify()

    # --- Canvas de fondo con gradiente simulado
    canvas = tk.Canvas(ventana, bg="#0D1B2A", highlightthickness=0)
    canvas.place(relx=0, rely=0, relwidth=1, relheight=1)

    # --- Franjas de color para simular gradiente diagonal
    for i in range(60):
        t = i / 60
        r = int(13  + t * (30  - 13))
        g = int(27  + t * (58  - 27))
        b = int(42  + t * (95  - 42))
        color = f"#{r:02x}{g:02x}{b:02x}"
        canvas.create_rectangle(
            i * 40, 0, (i + 1) * 40, 2000,
            fill=color, outline=""
        )

    # --- Líneas decorativas de fondo (estética corporativa industrial)
    for y in range(0, 1200, 80):
        canvas.create_line(0, y, 3000, y + 200,
                           fill="#1E3A5F", width=1)

    # --- Línea diagonal
    canvas.create_line(0, 0, 800, 1080, fill="#2A7FC1", width=2)
    canvas.create_line(200, 0, 1000, 1080, fill="#1E3A5F", width=1)

    # --- PANEL IZQUIERDO
    panel_izq = tk.Frame(ventana, bg="#0D1B2A")
    panel_izq.place(relx=0.0, rely=0.0, relwidth=0.42, relheight=1.0)

    # Contenido centrado verticalmente con spacers
    tk.Frame(panel_izq, bg="#0D1B2A").pack(expand=True)

    # Logo / siglas
    tk.Label(
        panel_izq,
        text="SGMI",
        font=("Segoe UI", 64, "bold"),
        bg="#0D1B2A",
        fg="#FFFFFF"
    ).pack(anchor="w", padx=60)

    # Línea de acento bajo el logo
    acento = tk.Frame(panel_izq, bg="#2A7FC1", height=4, width=80)
    acento.pack(anchor="w", padx=60, pady=(6, 18))

    tk.Label(
        panel_izq,
        text="Sistema de Gestión de\nMantenimiento e Inventario",
        font=("Segoe UI", 13),
        bg="#0D1B2A",
        fg="#7BAFD4",
        justify="left"
    ).pack(anchor="w", padx=60)

    tk.Frame(panel_izq, bg="#0D1B2A").pack(expand=True)

    # --- Footer izquierdo
    tk.Label(
        panel_izq,
        text="© 2026 · José Vaquerizo Del Águila",
        font=("Segoe UI", 8),
        bg="#0D1B2A",
        fg="white"
    ).pack(anchor="w", padx=60, pady=(0, 30))

    # --- DIVISOR VERTICAL
    tk.Frame(ventana, bg="#1E3A5F", width=1).place(
        relx=0.42, rely=0.1, relheight=0.8
    )

    # --- PANEL DERECHO: Formulario
    panel_der = tk.Frame(ventana, bg="#0D1B2A")
    panel_der.place(relx=0.42, rely=0.0, relwidth=0.58, relheight=1.0)

    # --- Card flotante centrada
    card = tk.Frame(
        panel_der,
        bg="#132336",
        highlightthickness=1,
        highlightbackground="#1E3A5F"
    )
    card.place(relx=0.5, rely=0.5, anchor="center", width=460, height=380)

    # --- Barra de acento superior de la card
    tk.Frame(card, bg="#2A7FC1", height=3).pack(fill="x")

    inner = tk.Frame(card, bg="#132336")
    inner.pack(fill="both", expand=True, padx=44, pady=36)

    # --- Título del formulario
    tk.Label(
        inner,
        text="Acceso al sistema",
        font=("Segoe UI", 18, "bold"),
        bg="#132336",
        fg="#FFFFFF"
    ).pack(anchor="w")

    tk.Label(
        inner,
        text="Introduce el nombre de tu empresa para continuar",
        font=("Segoe UI", 9),
        bg="#132336",
        fg="#4B7FA3"
    ).pack(anchor="w", pady=(4, 32))

    # --- Label del campo
    tk.Label(
        inner,
        text="NOMBRE DE LA EMPRESA",
        font=("Segoe UI", 8, "bold"),
        bg="#132336",
        fg="#4B7FA3",
    ).pack(anchor="w")

    # --- Entry con estilo oscuro
    entrada = tk.Entry(
        inner,
        font=("Segoe UI", 12),
        bg="#0D1B2A",
        fg="#FFFFFF",
        insertbackground="#2A7FC1",
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground="#1E3A5F",
        highlightcolor="#2A7FC1"
    )
    entrada.pack(fill="x", ipady=10, pady=(6, 28))
    entrada.focus()

    # --- Mensaje de validación (oculto por defecto)
    lbl_error = tk.Label(
        inner,
        text="",
        font=("Segoe UI", 8),
        bg="#132336",
        fg="#EF4444"
    )
    lbl_error.pack(anchor="w", pady=(0, 8))

    # --- Lógica continuar
    def continuar():
        nombre = entrada.get().strip()
        if not nombre:
            lbl_error.config(text="⚠  El nombre no puede estar vacío.")
            entrada.config(highlightbackground="#EF4444")
            return
        resultado["nombre"] = nombre
        ventana.destroy()

    def on_enter_hover(e):
        btn.config(bg="#1A5F96")

    def on_leave_hover(e):
        btn.config(bg="#2A7FC1")

    # --- Botón principal
    btn = tk.Button(
        inner,
        text="Ingresar al sistema  →",
        font=("Segoe UI", 11, "bold"),
        bg="#2A7FC1",
        fg="#FFFFFF",
        activebackground="#1A5F96",
        activeforeground="#FFFFFF",
        relief="flat",
        cursor="hand2",
        padx=20,
        pady=12,
        command=continuar
    )
    btn.pack(fill="x")
    btn.bind("<Enter>", on_enter_hover)
    btn.bind("<Leave>", on_leave_hover)

    # --- Bind Enter para confirmar
    ventana.bind("<Return>", lambda e: continuar())
    # --- Bind Escape para salir
    ventana.bind("<Escape>", lambda e: ventana.destroy())

    ventana.mainloop()
    return resultado["nombre"]