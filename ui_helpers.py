import os
import tkinter as tk
from tkinter import ttk
from typing import Literal
import sys as _sys

if getattr(_sys, "frozen", False):
    _ASSETS_BASE = os.path.dirname(_sys.executable)
else:
    _ASSETS_BASE = os.path.dirname(os.path.abspath(__file__))

RUTA_LOGO = os.path.join(_ASSETS_BASE, "assets", "icono.ico")
RUTA_LOGO_PNG = os.path.join(_ASSETS_BASE, "assets", "LogoFrutos.png")

class Colores:
    primary: str
    primary_dark: str
    primary_lt: str
    sidebar: str
    sidebar_dark: str
    sidebar_lt: str
    sidebar_text: str
    sidebar_nav: str
    inicio_bg: str
    inicio_card: str
    inicio_border: str
    inicio_muted: str
    bg: str
    surface: str
    input: str
    input_purple: str
    border: str
    border_purple: str
    text: str
    text_dark: str
    text_card: str
    muted: str
    muted_alt: str
    blue: str
    blue_dark: str
    purple: str
    purple_dark: str
    purple_lt: str
    accent: str
    accent_hover: str
    success: str
    success_dark: str
    warning: str
    warning_dark: str
    danger: str
    danger_dark: str
    confirm: str
    confirm_dark: str
    cancel_red: str
    cancel_red_dark: str
    card_hover: str
    card_active: str
    card_selected: str
    grey_btn: str
    weekend_bg: str
    weekend_purple: str

    def __init__(self, datos):
        for clave, valor in datos.items():
            setattr(self, clave, valor)

C = Colores({
    # ── Azul corporativo (módulos principales) ────────────────────────────────
    "primary":          "#1E3A5F",
    "primary_dark":     "#162D4A",
    "primary_lt":       "#2A7FC1",

    # ── Sidebar ───────────────────────────────────────────────────────────────
    "sidebar":          "#1E3A5F",   # mismo que primary
    "sidebar_dark":     "#162D4A",   # mismo que primary_dark
    "sidebar_lt":       "#2A4D73",
    "sidebar_text":     "#7BAFD4",
    "sidebar_nav":      "#94B8D4",

    # ── Pantalla de inicio (fondo oscuro) ─────────────────────────────────────
    "inicio_bg":        "#0D1B2A",
    "inicio_card":      "#132336",
    "inicio_border":    "#1E3A5F",
    "inicio_muted":     "#4B7FA3",

    # ── Fondos y superficies ──────────────────────────────────────────────────
    "bg":               "#F4F6F9",
    "surface":          "#FFFFFF",
    "input":            "#F0F6FF",
    "input_purple":     "#F8F7FF",   # usado en preventivo

    # ── Bordes ────────────────────────────────────────────────────────────────
    "border":           "#E0E8F0",
    "border_purple":    "#E0E0E8",   # usado en preventivo

    # ── Texto ─────────────────────────────────────────────────────────────────
    "text":             "#1E293B",
    "text_dark":        "#1A1A2E",   # usado en preventivo
    "text_card":        "#2C3E50",   # usado en confirmacion_aviso
    "muted":            "#64748B",
    "muted_alt":        "#6B7280",   # usado en preventivo

    # ── Azul acción (botones secundarios, historial) ──────────────────────────
    "blue":             "#2A7FC1",   # mismo que primary_lt
    "blue_dark":        "#1A5F96",

    # ── Púrpura (módulo mantenimiento preventivo) ─────────────────────────────
    "purple":           "#4B1D8F",
    "purple_dark":      "#3A1570",
    "purple_lt":        "#6C3DB5",
    "accent":           "#7C4DFF",
    "accent_hover":     "#C4B5E8",   # texto secundario sobre fondo púrpura

    # ── Semáforo: éxito / aviso / peligro ─────────────────────────────────────
    "success":          "#22C55E",
    "success_dark":     "#16A34A",
    "warning":          "#F59E0B",
    "warning_dark":     "#D97706",
    "danger":           "#EF4444",
    "danger_dark":      "#C53030",

    # ── Confirmación (botones de confirmacion_aviso) ───────────────────────────
    "confirm":          "#1E8449",
    "confirm_dark":     "#196F3D",
    "cancel_red":       "#C0392B",
    "cancel_red_dark":  "#922B21",

    # ── Tarjetas del menú principal ───────────────────────────────────────────
    "card_hover":       "#EBF4FF",
    "card_active":      "#D6E8F7",
    "card_selected":    "#EDE8FA",   # usado en preventivo

    # ── Miscelánea ────────────────────────────────────────────────────────────
    "grey_btn":         "#4B5563",   # hover de botones "Volver/Cerrar"
    "weekend_bg":       "#EBF4FF",   # DateEntry fines de semana
    "weekend_purple":   "#F0EEFF",   # Calendario preventivo fines de semana
})

# ─── HELPERS DE UI ────────────────────────────────────────────────────────────

def fade_out(win, alpha=1.0):
    alpha -= 0.05
    if alpha > 0:
        win.attributes("-alpha", alpha)
        win.after(10, fade_out, win, alpha)
    else:
        win.withdraw()
        win.attributes("-alpha", 1.0)

def fade_in(win, alpha=0.0):
    win.attributes("-alpha", alpha)
    alpha += 0.03  # Más pequeño = más suave

    if alpha < 1.0:
        win.after(15, fade_in, win, alpha)
    else:
        win.attributes("-alpha", 1.0)

def make_form(parent, titulo, subtitulo="", ancho=460, alto=460, color_header=None):

    # --- Crea una ventana Toplevel con header coloreado, card interior
    # y dos zonas (body, footer) listas para añadir widgets.
    if color_header is None:
        color_header = C.primary

    form = tk.Toplevel(parent)
    form.title(titulo)
    form.geometry(f"{ancho}x{alto}")
    form.resizable(False, False)
    form.configure(bg=C.bg)
    form.grab_set()
    form.transient(parent)
    try:
        form.iconbitmap(RUTA_LOGO)
    except tk.TclError:
        pass

    hdr = tk.Frame(form, bg=color_header, height=64)
    hdr.pack(fill="x")
    hdr.pack_propagate(False)
    tk.Label(hdr, text=titulo,
             font=("Segoe UI", 12, "bold"),
             fg="white", bg=color_header).pack(side="left", padx=20, pady=(16, 4))
    if subtitulo:
        tk.Label(hdr, text=subtitulo,
                 font=("Segoe UI", 8),
                 fg=C.sidebar_text, bg=color_header).pack(
                     side="left", padx=4, pady=(22, 0))

    card = tk.Frame(form, bg=C.surface,
                    highlightbackground=C.border, highlightthickness=1)
    card.pack(fill="both", expand=True, padx=20, pady=14)

    body = tk.Frame(card, bg=C.surface)
    body.pack(fill="both", expand=True, padx=24, pady=18)

    footer = tk.Frame(card, bg=C.surface)
    footer.pack(fill="x", padx=24, pady=(0, 18))

    return form, body, footer

def make_entry(parent, row, label, color_accent=None, color_primary=None):
    # --- Añade un Label + Entry en un grid.
    if color_accent  is None: color_accent  = C.accent
    if color_primary is None: color_primary = C.primary

    tk.Label(parent, text=label,
             font=("Segoe UI", 8, "bold"),
             fg=C.muted, bg=C.surface).grid(
                 row=row, column=0, sticky="w", pady=(10, 2))
    e = tk.Entry(parent,
                 font=("Segoe UI", 10),
                 bg=C.input, fg=C.text,
                 relief="flat", bd=0,
                 highlightthickness=1,
                 highlightbackground=C.border,
                 highlightcolor=color_accent,
                 insertbackground=color_primary)
    e.grid(row=row, column=1, sticky="ew",
           padx=(12, 0), pady=(10, 2), ipady=6)
    return e

def make_combo(parent, row, label, values):
    # --- Añade un Label + Combobox en un grid.
    tk.Label(parent, text=label,
             font=("Segoe UI", 8, "bold"),
             fg=C.muted, bg=C.surface).grid(
                 row=row, column=0, sticky="w", pady=(10, 2))
    var = tk.StringVar()
    cb  = ttk.Combobox(parent, textvariable=var, values=values,
                       state="readonly", font=("Segoe UI", 10))
    cb.grid(row=row, column=1, sticky="ew",
            padx=(12, 0), pady=(10, 2), ipady=4)
    return var, cb

def btn_primario(parent, texto, cmd, color=None, color_dark=None):
    # --- Botón principal (relleno de color).
    if color      is None: color      = C.primary
    if color_dark is None: color_dark = C.primary_dark

    b = tk.Button(parent, text=texto, command=cmd,
                  font=("Segoe UI", 10, "bold"),
                  bg=color, fg="white",
                  activebackground=color_dark, activeforeground="white",
                  relief="flat", cursor="hand2", padx=18, pady=8)
    b.pack(side="right", padx=(8, 0))
    b.bind("<Enter>", lambda e: b.config(bg=color_dark))
    b.bind("<Leave>", lambda e: b.config(bg=color))
    return b

def btn_secundario(parent, texto, cmd):
    # --- Botón secundario (borde, sin relleno).
    b = tk.Button(parent, text=texto, command=cmd,
                  font=("Segoe UI", 10),
                  bg=C.surface, fg=C.muted,
                  activebackground=C.border,
                  relief="flat", cursor="hand2",
                  highlightthickness=1,
                  highlightbackground=C.border,
                  padx=14, pady=8)
    b.pack(side="right")
    b.bind("<Enter>", lambda e: b.config(bg=C.border))
    b.bind("<Leave>", lambda e: b.config(bg=C.surface))
    return b

def btn_accion(parent, texto, cmd, color, color_dark, lado: Literal["left", "right", "top", "bottom"] ="left", padx=6, pady=11):
    # --- Botón de acción genérico para footers de módulos.
    b = tk.Button(parent, text=texto, command=cmd,
                  font=("Segoe UI", 10, "bold"),
                  bg=color, fg="white",
                  activebackground=color_dark, activeforeground="white",
                  relief="flat", cursor="hand2",
                  padx=22, pady=pady)
    b.pack(side=lado, padx=padx)
    b.bind("<Enter>", lambda e, btn=b: btn.config(bg=color_dark))
    b.bind("<Leave>", lambda e, btn=b: btn.config(bg=color))
    return b