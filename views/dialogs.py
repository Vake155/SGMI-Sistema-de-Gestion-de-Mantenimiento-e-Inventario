import tkinter as tk
from ui_helpers import RUTA_LOGO, C

def confirmacion_aviso(root, mensaje):
    respuesta = {"valor": False}

    ventana = tk.Toplevel(root)
    ventana.title("Confirmación - SGMI")
    ventana.resizable(False, False)
    ventana.transient(root)
    try:
        ventana.iconbitmap(RUTA_LOGO)
    except tk.TclError:
        pass
    ventana.grab_set()
    ventana.focus_force()
    ventana.configure(bg=C.bg)

    # ─── CENTRAR ──────────────────────────────────────────────────────────────
    ancho, alto = 460, 260
    ventana.update_idletasks()
    x = (ventana.winfo_screenwidth()  // 2) - (ancho // 2)
    y = (ventana.winfo_screenheight() // 2) - (alto // 2)
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")

    # ─── HEADER ───────────────────────────────────────────────────────────────
    hdr = tk.Frame(ventana, bg=C.primary, height=48)
    hdr.pack(fill="x")
    hdr.pack_propagate(False)
    tk.Label(hdr, text="⚠️  Confirmación requerida",
             font=("Segoe UI", 10, "bold"),
             fg="white", bg=C.primary).pack(side="left", padx=20, pady=12)

    # ─── CARD ─────────────────────────────────────────────────────────────────
    card = tk.Frame(ventana, bg=C.surface,
                    highlightbackground=C.border, highlightthickness=1)
    card.pack(fill="both", expand=True, padx=20, pady=14)

    # Mensaje
    tk.Label(card, text=mensaje,
             font=("Segoe UI", 12),
             bg=C.surface, fg=C.text_card,
             wraplength=380, justify="center").pack(pady=(28, 20))

    # Separador
    tk.Frame(card, bg=C.border, height=1).pack(fill="x", padx=20)

    # ─── BOTONES ──────────────────────────────────────────────────────────────
    def elegir(valor):
        respuesta["valor"] = valor
        ventana.destroy()

    frame_botones = tk.Frame(card, bg=C.surface)
    frame_botones.pack(pady=16)

    # Cancelar
    btn_no = tk.Button(frame_botones, text="✕  Cancelar",
                       font=("Segoe UI", 10, "bold"),
                       bg=C.cancel_red, fg="white",
                       activebackground=C.cancel_red_dark, activeforeground="white",
                       relief="flat", cursor="hand2",
                       padx=20, pady=8,
                       command=lambda: elegir(False))
    btn_no.pack(side="left", padx=(0, 10))
    btn_no.bind("<Enter>", lambda e: btn_no.config(bg=C.cancel_red_dark))
    btn_no.bind("<Leave>", lambda e: btn_no.config(bg=C.cancel_red))

    # Confirmar
    btn_si = tk.Button(frame_botones, text="✔  Confirmar",
                       font=("Segoe UI", 10, "bold"),
                       bg=C.confirm, fg="white",
                       activebackground=C.confirm_dark, activeforeground="white",
                       relief="flat", cursor="hand2",
                       padx=20, pady=8,
                       command=lambda: elegir(True))
    btn_si.pack(side="left")
    btn_si.bind("<Enter>", lambda e: btn_si.config(bg=C.confirm_dark))
    btn_si.bind("<Leave>", lambda e: btn_si.config(bg=C.confirm))

    # Atajos
    ventana.bind("<Return>", lambda e: elegir(True))
    ventana.bind("<Escape>", lambda e: elegir(False))

    ventana.wait_window()
    return respuesta["valor"]

def notificacion(root, mensaje, titulo="Aviso", color_acento=None):
    if color_acento is None:
        color_acento = "#1E3A5F"

    notif = tk.Toplevel(root)
    notif.title(titulo)
    notif.resizable(False, False)
    notif.grab_set()
    notif.focus_force()
    notif.transient(root)
    notif.iconbitmap(RUTA_LOGO)
    notif.configure(bg=C.bg)

    ancho, alto = 440, 220
    notif.update_idletasks()
    x = (notif.winfo_screenwidth() // 2) - (ancho // 2)
    y = (notif.winfo_screenheight() // 2) - (alto // 2)
    notif.geometry(f"{ancho}x{alto}+{x}+{y}")

    # Barra de acento superior
    tk.Frame(notif, bg=color_acento, height=4).pack(fill="x")

    # Card interior
    card = tk.Frame(notif, bg=C.surface,
                    highlightbackground=C.border, highlightthickness=1)
    card.pack(fill="both", expand=True, padx=20, pady=14)

    inner = tk.Frame(card, bg=C.surface)
    inner.pack(fill="both", expand=True, padx=24, pady=20)

    # Título
    tk.Label(inner, text=titulo,
             font=("Segoe UI", 12, "bold"),
             fg=color_acento, bg=C.surface).pack(anchor="w")

    # Separador
    tk.Frame(inner, bg=C.border, height=1).pack(fill="x", pady=(8, 12))

    # Mensaje
    tk.Label(inner, text=mensaje,
             font=("Segoe UI", 10),
             fg=C.text, bg=C.surface,
             wraplength=370, justify="left").pack(anchor="w")

    # Footer con botón
    footer = tk.Frame(card, bg=C.surface)
    footer.pack(fill="x", padx=24, pady=(0, 16))

    def cerrar():
        notif.destroy()
        root.focus_force()
        root.lift()

    b = tk.Button(footer, text="Aceptar", command=cerrar,
                  font=("Segoe UI", 10, "bold"),
                  bg=color_acento, fg="white",
                  activebackground="#162D4A",
                  relief="flat", cursor="hand2",
                  padx=18, pady=7)
    b.pack(side="right")
    b.bind("<Enter>", lambda e: b.config(bg="#162D4A"))
    b.bind("<Leave>", lambda e: b.config(bg=color_acento))

    notif.bind("<Return>", lambda e: cerrar())
    notif.bind("<Escape>", lambda e: cerrar())

    notif.wait_window()