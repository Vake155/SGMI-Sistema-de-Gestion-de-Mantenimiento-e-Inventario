from reportlab.graphics.barcode import code128
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, Image
)
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4
from datetime import datetime
from tkinter import filedialog
from ui_helpers import RUTA_LOGO

# ─── COLORES CORPORATIVOS REYES ──────────────────────────────
color_principal = colors.HexColor("#1E3A5F")
color_acento = colors.HexColor("#2A7FC1")
color_fila = colors.HexColor("#F4F6F9")
color_texto = colors.HexColor("#1E293B")

def generar_pdf_bajo_stock(ventana, productos):

    nombre_defecto = f"reporte_bajo_stock_{datetime.now().strftime('%Y%m%d')}.pdf"

    ventana.iconbitmap(RUTA_LOGO)

    ruta_archivo = filedialog.asksaveasfilename(
        parent=ventana,
        defaultextension=".pdf",
        initialfile=nombre_defecto,
        filetypes=[("Archivo PDF", "*.pdf")],
        title="Guardar reporte de bajo stock"
    )

    # Si el usuario cancela
    if not ruta_archivo:
        return None

    # === CREACION DEL DOCUMENTO ===
    doc = SimpleDocTemplate(
        ruta_archivo,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    elementos = []
    estilos = getSampleStyleSheet()

    # Logo
    logo = Image(RUTA_LOGO, width=2*inch, height=2*inch)
    elementos.append(logo)
    elementos.append(Spacer(1, 15))

    # Título
    estilo_titulo = ParagraphStyle(
        name="TituloCorporativo",
        parent=estilos["Heading1"],
        fontSize=18,
        textColor=color_principal
    )

    def _linea():
        t = Table([[""]], colWidths=[doc.width], rowHeights=[2])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), color_acento),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        return t

    elementos.append(_linea())
    elementos.append(Spacer(1, 12))

    elementos.append(Paragraph("REPORTE DE PRODUCTOS CON BAJO STOCK", estilo_titulo))

    elementos.append(Spacer(1, 8))
    elementos.append(_linea())
    elementos.append(Spacer(1, 12))

    # Info general
    fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")
    elementos.append(Paragraph(f"<b>Fecha:</b> {fecha_actual}", estilos["Normal"]))
    elementos.append(Paragraph(f"<b>Total productos en alerta:</b> {len(productos)}", estilos["Normal"]))
    elementos.append(Spacer(1, 20))

    # Tabla
    # ── estilo para cabecera blanca ──
    estilo_cabecera = ParagraphStyle(
        name="CabeceraBlanca",
        parent=estilos["Normal"],
        fontSize=9,
        textColor=colors.white,
        leading=11
    )

    data = [[
        Paragraph("<b>Producto</b>", estilo_cabecera),
        Paragraph("<b>Descripción</b>", estilo_cabecera),
        Paragraph("<b>Cantidad</b>", estilo_cabecera),
        Paragraph("<b>Código de barras</b>", estilo_cabecera),
    ]]

    for nombre, cantidad, descripcion, codigo in productos:

        if codigo:
            codigo_elemento = code128.Code128(
                codigo,
                barHeight=30,
                barWidth=0.6,
                humanReadable=True
            )
        else:
            codigo_elemento = "—"

        data.append([
            nombre or "—",
            descripcion or "—",
            cantidad,
            codigo_elemento,
        ])

    tabla = Table(data, colWidths=[150, 180, 60, 120], rowHeights=50)
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), color_principal),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BACKGROUND", (0, 1), (-1, -1), color_fila),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    estilo_footer = ParagraphStyle(
        name="Footer",
        parent=estilos["Normal"],
        fontSize=8,
        textColor=colors.grey
    )

    elementos.append(tabla)
    elementos.append(Spacer(1, 25))

    elementos.append(Paragraph(
        "Documento generado automáticamente por el Sistema de Gestión de Mantenimiento Industrial (SGMI).",
        estilo_footer
    ))

    doc.build(elementos)

    return ruta_archivo

def generar_pdf_historial_activo(nombre_activo, datos, ventana):

    if not datos:
        return None

    ventana.winfo_toplevel().iconbitmap(RUTA_LOGO)

    nombre_defecto = f"Historial_{nombre_activo.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf"

    ruta_archivo = filedialog.asksaveasfilename(
        parent=ventana,
        defaultextension=".pdf",
        initialfile=nombre_defecto,
        filetypes=[("Archivo PDF", "*.pdf")],
        title="Guardar reporte de historial"
    )

    if not ruta_archivo:
        return None

    # ─── DOCUMENTO ───────────────────────────────────────────────
    doc = SimpleDocTemplate(
        ruta_archivo,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=50,
        bottomMargin=40
    )

    elementos = []
    estilos = getSampleStyleSheet()

    # ─── LOGO ─────────────────────────────────────────────────────
    elementos.append(Image(RUTA_LOGO, width=2*inch, height=2*inch))
    elementos.append(Spacer(1, 15))

    # ─── TÍTULO ───────────────────────────────────────────────────
    estilo_titulo = ParagraphStyle(
        name="TituloCorp",
        parent=estilos["Heading1"],
        fontSize=18,
        textColor=color_principal,
        spaceAfter=6
    )

    # Línea separadora corporativa fina
    tabla_linea = Table(
        [[""]],
        colWidths=[doc.width],
        rowHeights=[2]
    )

    tabla_linea.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color_acento),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))

    elementos.append(tabla_linea)
    elementos.append(Spacer(1, 12))

    elementos.append(Paragraph(
        "REPORTE OFICIAL DE HISTORIAL DE MANTENIMIENTOS CORRECTIVOS",
        estilo_titulo
    ))

    elementos.append(Spacer(1, 8))

    elementos.append(tabla_linea)
    elementos.append(Spacer(1, 12))

    # ─── INFORMACIÓN GENERAL ─────────────────────────────────────
    estilo_info = ParagraphStyle(
        name="Info",
        parent=estilos["Normal"],
        fontSize=11,
        textColor=color_texto
    )

    elementos.append(Paragraph(f"<b>Activo:</b> {nombre_activo}", estilo_info))
    elementos.append(Paragraph(f"<b>Fecha de generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}", estilo_info))
    elementos.append(Paragraph(f"<b>Total de intervenciones registradas:</b> {len(datos)}", estilo_info))
    elementos.append(Spacer(1, 20))

    # ─── TABLA PROFESIONAL ───────────────────────────────────────
    estilo_celda = ParagraphStyle(
        name="Celda",
        parent=estilos["Normal"],
        fontSize=9,
        textColor=color_texto,
        leading=11
    )

    # ── estilo para cabecera blanca ──
    estilo_cabecera = ParagraphStyle(
        name="CabeceraBlanca",
        parent=estilos["Normal"],
        fontSize=9,
        textColor=colors.white,
        leading=11
    )

    data = [[
        Paragraph("<b>Fecha Inicio</b>", estilo_cabecera),
        Paragraph("<b>Fecha Fin</b>", estilo_cabecera),
        Paragraph("<b>Descripción</b>", estilo_cabecera),
        Paragraph("<b>Productos Utilizados</b>", estilo_cabecera)
    ]]

    for fila in datos:
        fila_formateada = [
            Paragraph(str(fila[0]), estilo_celda),
            Paragraph(str(fila[1]), estilo_celda),
            Paragraph(str(fila[2]), estilo_celda),
            Paragraph(str(fila[3] or "—"), estilo_celda),
        ]
        data.append(fila_formateada)

    tabla = Table(data, colWidths=[80, 80, 190, 130])

    tabla.setStyle(TableStyle([

        # Encabezado
        ("BACKGROUND", (0, 0), (-1, 0), color_principal),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        # Cuerpo
        ("BACKGROUND", (0, 1), (-1, -1), color_fila),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),

        # Padding elegante
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    elementos.append(tabla)
    elementos.append(Spacer(1, 25))

    # ─── PIE INSTITUCIONAL ───────────────────────────────────────
    estilo_footer = ParagraphStyle(
        name="Footer",
        parent=estilos["Normal"],
        fontSize=8,
        textColor=colors.grey
    )

    elementos.append(Paragraph(
        "Documento generado automáticamente por el Sistema de Gestión de Mantenimiento Industrial (SGMI).",
        estilo_footer
    ))

    doc.build(elementos)

    return ruta_archivo

def generar_pdf_activos(ventana, datos):

    if not datos:
        return None

    ventana.winfo_toplevel().iconbitmap(RUTA_LOGO)

    nombre_defecto = f"Listado_Activos_{datetime.now().strftime('%Y%m%d')}.pdf"

    ruta_archivo = filedialog.asksaveasfilename(
        parent=ventana,
        defaultextension=".pdf",
        initialfile=nombre_defecto,
        filetypes=[("Archivo PDF", "*.pdf")],
        title="Guardar listado de activos"
    )

    if not ruta_archivo:
        return None

    # ─── DOCUMENTO ───────────────────────────────────────────────
    doc = SimpleDocTemplate(
        ruta_archivo,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=50,
        bottomMargin=40
    )

    elementos = []
    estilos = getSampleStyleSheet()

    # ─── LOGO ─────────────────────────────────────────────────────
    elementos.append(Image(RUTA_LOGO, width=2*inch, height=2*inch))
    elementos.append(Spacer(1, 15))

    # ─── LÍNEA CORPORATIVA FINA ──────────────────────────────────
    tabla_linea = Table(
        [[""]],
        colWidths=[doc.width],
        rowHeights=[2]
    )

    tabla_linea.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color_acento),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))

    elementos.append(tabla_linea)
    elementos.append(Spacer(1, 12))

    # ─── TÍTULO ───────────────────────────────────────────────────
    estilo_titulo = ParagraphStyle(
        name="TituloCorp",
        parent=estilos["Heading1"],
        fontSize=18,
        textColor=color_principal,
        spaceAfter=6
    )

    elementos.append(Paragraph(
        "REPORTE OFICIAL – LISTADO GENERAL DE ACTIVOS / EQUIPOS",
        estilo_titulo
    ))

    elementos.append(Spacer(1, 8))
    elementos.append(tabla_linea)
    elementos.append(Spacer(1, 12))

    # ─── INFORMACIÓN GENERAL ─────────────────────────────────────
    estilo_info = ParagraphStyle(
        name="Info",
        parent=estilos["Normal"],
        fontSize=11,
        textColor=color_texto
    )

    elementos.append(Paragraph(
        f"<b>Fecha de generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        estilo_info
    ))

    elementos.append(Paragraph(
        f"<b>Total de activos registrados:</b> {len(datos)}",
        estilo_info
    ))

    elementos.append(Spacer(1, 20))

    # ─── TABLA PROFESIONAL ───────────────────────────────────────
    estilo_celda = ParagraphStyle(
        name="Celda",
        parent=estilos["Normal"],
        fontSize=9,
        textColor=color_texto,
        leading=11
    )

    # ── estilo para cabecera blanca ──
    estilo_cabecera = ParagraphStyle(
        name="CabeceraBlanca",
        parent=estilos["Normal"],
        fontSize=9,
        textColor=colors.white,
        leading=11
    )

    data = [[
        Paragraph("<b>Nombre</b>", estilo_cabecera),
        Paragraph("<b>Descripción</b>", estilo_cabecera),
        Paragraph("<b>Año</b>", estilo_cabecera),
        Paragraph("<b>Modelo</b>", estilo_cabecera),
        Paragraph("<b>Nº Serie</b>", estilo_cabecera),
        Paragraph("<b>kW</b>", estilo_cabecera)
    ]]

    for fila in datos:
        _, nombre, desc, anio, modelo, n_serie, kw = fila

        data.append([
            Paragraph(str(nombre or ""), estilo_celda),
            Paragraph(str(desc or ""), estilo_celda),
            Paragraph(str(anio or ""), estilo_celda),
            Paragraph(str(modelo or ""), estilo_celda),
            Paragraph(str(n_serie or ""), estilo_celda),
            Paragraph(str(kw or ""), estilo_celda),
        ])

    tabla = Table(data, colWidths=[90, 170, 45, 80, 80, 45])

    tabla.setStyle(TableStyle([

        # Encabezado
        ("BACKGROUND", (0, 0), (-1, 0), color_principal),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        # Cuerpo
        ("BACKGROUND", (0, 1), (-1, -1), color_fila),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),

        # Padding elegante
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    elementos.append(tabla)
    elementos.append(Spacer(1, 25))

    # ─── PIE INSTITUCIONAL ───────────────────────────────────────
    estilo_footer = ParagraphStyle(
        name="Footer",
        parent=estilos["Normal"],
        fontSize=8,
        textColor=colors.grey
    )

    elementos.append(Paragraph(
        "Documento generado automáticamente por el Sistema de Gestión de Mantenimiento Industrial (SGMI).",
        estilo_footer
    ))

    doc.build(elementos)

    return ruta_archivo

def generar_pdf_productos(ventana, datos):

    if not datos:
        return None

    ventana.winfo_toplevel().iconbitmap(RUTA_LOGO)

    nombre_defecto = f"Listado_Productos_{datetime.now().strftime('%Y%m%d')}.pdf"

    ruta_archivo = filedialog.asksaveasfilename(
        parent=ventana,
        defaultextension=".pdf",
        initialfile=nombre_defecto,
        filetypes=[("Archivo PDF", "*.pdf")],
        title="Guardar listado de productos"
    )

    if not ruta_archivo:
        return None

    doc = SimpleDocTemplate(
        ruta_archivo,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=50,
        bottomMargin=40
    )

    elementos = []
    estilos = getSampleStyleSheet()

    elementos.append(Image(RUTA_LOGO, width=2*inch, height=2*inch))
    elementos.append(Spacer(1, 15))

    tabla_linea = Table([[""]], colWidths=[doc.width], rowHeights=[2])
    tabla_linea.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color_acento),
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))

    elementos.append(tabla_linea)
    elementos.append(Spacer(1, 12))

    estilo_titulo = ParagraphStyle(
        name="TituloCorp",
        parent=estilos["Heading1"],
        fontSize=18,
        textColor=color_principal,
        spaceAfter=6
    )

    elementos.append(Paragraph("REPORTE OFICIAL – LISTADO GENERAL DE PRODUCTOS", estilo_titulo))
    elementos.append(Spacer(1, 8))
    elementos.append(tabla_linea)
    elementos.append(Spacer(1, 12))

    estilo_info = ParagraphStyle(
        name="Info",
        parent=estilos["Normal"],
        fontSize=11,
        textColor=color_texto
    )

    elementos.append(Paragraph(f"<b>Fecha de generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}", estilo_info))
    elementos.append(Paragraph(f"<b>Total de productos registrados:</b> {len(datos)}", estilo_info))
    elementos.append(Spacer(1, 20))

    estilo_celda = ParagraphStyle(
        name="Celda",
        parent=estilos["Normal"],
        fontSize=9,
        textColor=color_texto,
        leading=11
    )

    # ── estilo para cabecera blanca ──
    estilo_cabecera = ParagraphStyle(
        name="CabeceraBlanca",
        parent=estilos["Normal"],
        fontSize=9,
        textColor=colors.white,
        leading=11
    )

    data = [[
        Paragraph("<b>Nombre</b>", estilo_cabecera),
        Paragraph("<b>Descripción</b>", estilo_cabecera),
        Paragraph("<b>Cantidad</b>", estilo_cabecera),
        Paragraph("<b>Código de barras</b>", estilo_cabecera),
    ]]

    for fila in datos:
        _, nombre, desc, cantidad, codigo = fila

        if codigo:
            codigo_elemento = code128.Code128(
                str(codigo),
                barHeight=30,
                barWidth=0.6,
                humanReadable=True
            )
        else:
            codigo_elemento = "—"

        data.append([
            Paragraph(str(nombre or "—"), estilo_celda),
            Paragraph(str(desc or "—"), estilo_celda),
            Paragraph(str(cantidad or "—"), ParagraphStyle(
                name="CeldaCentrada",
                parent=estilo_celda,
                alignment=1
            )),
            codigo_elemento,
        ])

    tabla = Table(data, colWidths=[100, 180, 60, 130], rowHeights=50)
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), color_principal),
        ("TEXTCOLOR",  (0, 0), (-1, 0), colors.white),
        ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN",      (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
        ("BACKGROUND", (0, 1), (-1, -1), color_fila),
        ("GRID",       (0, 0), (-1, -1), 0.5, colors.grey),
        ("LEFTPADDING",   (0, 0), (-1, -1), 6),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 6),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    elementos.append(tabla)
    elementos.append(Spacer(1, 25))

    estilo_footer = ParagraphStyle(
        name="Footer",
        parent=estilos["Normal"],
        fontSize=8,
        textColor=colors.grey
    )

    elementos.append(Paragraph(
        "Documento generado automáticamente por el Sistema de Gestión de Mantenimiento Industrial (SGMI).",
        estilo_footer
    ))

    doc.build(elementos)

    return ruta_archivo

# ─── HELPER INTERNO ──────────────────────────────────────────────────────────

def _doc_base(ruta, titulo_pdf):
    """Crea el SimpleDocTemplate y devuelve (doc, elementos, estilos, colores)."""
    doc = SimpleDocTemplate(
        ruta, pagesize=A4,
        rightMargin=40, leftMargin=40,
        topMargin=50,   bottomMargin=40
    )
    estilos  = getSampleStyleSheet()

    linea = Table([[""]], colWidths=[doc.width], rowHeights=[2])
    linea.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), color_acento),
        ("LEFTPADDING",   (0,0),(-1,-1), 0),
        ("RIGHTPADDING",  (0,0),(-1,-1), 0),
        ("TOPPADDING",    (0,0),(-1,-1), 0),
        ("BOTTOMPADDING", (0,0),(-1,-1), 0),
    ]))

    estilo_titulo = ParagraphStyle(
        "TituloCorp", parent=estilos["Heading1"],
        fontSize=16, textColor=color_principal, spaceAfter=6
    )
    estilo_info = ParagraphStyle(
        "Info", parent=estilos["Normal"],
        fontSize=10, textColor=color_texto
    )
    estilo_celda = ParagraphStyle(
        "Celda", parent=estilos["Normal"],
        fontSize=9, textColor=color_texto, leading=11
    )
    # ── estilo para cabecera blanca (usado en _tabla_std) ──
    estilo_cabecera = ParagraphStyle(
        "CabeceraBlanca", parent=estilos["Normal"],
        fontSize=9, textColor=colors.white, leading=11
    )
    estilo_footer = ParagraphStyle(
        "Footer", parent=estilos["Normal"],
        fontSize=8, textColor=colors.grey
    )

    elementos = [
        Image(RUTA_LOGO, width=2 * inch, height=2 * inch),
        Spacer(1, 12),
        linea,
        Spacer(1, 10),
        Paragraph(titulo_pdf, estilo_titulo),
        Spacer(1, 6),
        linea,
        Spacer(1, 12),
        Paragraph(
            f"<b>Fecha de generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            estilo_info
        ),
    ]

    colores_cfg = {
        "rojo": color_principal, "amarillo": color_acento,
        "gris": color_fila, "texto": color_texto,
    }
    estilos_cfg = {
        "titulo": estilo_titulo, "info": estilo_info,
        "celda": estilo_celda,   "footer": estilo_footer,
        "cabecera": estilo_cabecera,  # ← nuevo
    }
    return doc, elementos, estilos_cfg, colores_cfg


def _tabla_std(datos, cabeceras, anchos, colores_cfg, estilo_celda, alternado=True, estilo_cabecera=None):
    """Genera una tabla ReportLab con estilo corporativo."""
    color_primero = colores_cfg["rojo"]
    color_segundo = colores_cfg["gris"]

    # Si no se pasa estilo_cabecera explícito, creamos uno blanco sobre la marcha
    if estilo_cabecera is None:
        from reportlab.lib.styles import getSampleStyleSheet as _gss
        _base = _gss()["Normal"]
        estilo_cabecera = ParagraphStyle(
            "_CabeceraFallback", parent=_base,
            fontSize=9, textColor=colors.white, leading=11
        )

    data = [[Paragraph(f"<b>{c}</b>", estilo_cabecera) for c in cabeceras]]
    for fila in datos:
        data.append([Paragraph(str(v or "—"), estilo_celda) for v in fila])

    tabla = Table(data, colWidths=anchos, repeatRows=1)
    ts = [
        ("BACKGROUND", (0,0), (-1,0), color_primero),
        ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
        ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
        ("ALIGN",      (0,0), (-1,0), "CENTER"),
        ("VALIGN",     (0,0), (-1,-1), "TOP"),
        ("GRID",       (0,0), (-1,-1), 0.4, colors.grey),
        ("LEFTPADDING",   (0,0),(-1,-1), 6),
        ("RIGHTPADDING",  (0,0),(-1,-1), 6),
        ("TOPPADDING",    (0,0),(-1,-1), 5),
        ("BOTTOMPADDING", (0,0),(-1,-1), 5),
    ]
    if alternado:
        for i in range(1, len(data)):
            bg = color_segundo if i % 2 == 0 else colors.white
            ts.append(("BACKGROUND", (0,i), (-1,i), bg))
    tabla.setStyle(TableStyle(ts))
    return tabla


def _pie(elementos, estilos_cfg):
    elementos.append(Spacer(1, 20))
    elementos.append(Paragraph(
        "Documento generado automáticamente por el Sistema de Gestión de Mantenimiento Industrial (SGMI).",
        estilos_cfg["footer"]
    ))


# ─── REPORTE: INCIDENCIAS ────────────────────────────────────────────────────

def generar_pdf_incidencias(ventana, por_gravedad, por_estado, por_mes):
    nombre_defecto = f"Reporte_Incidencias_{datetime.now().strftime('%Y%m%d')}.pdf"
    ventana.winfo_toplevel().iconbitmap(__import__("ui_helpers").RUTA_LOGO)
    ruta = filedialog.asksaveasfilename(
        parent=ventana, defaultextension=".pdf",
        initialfile=nombre_defecto,
        filetypes=[("Archivo PDF", "*.pdf")],
        title="Guardar reporte de incidencias"
    )
    if not ruta:
        return None

    doc, elementos, estilos_cfg, colores_cfg = _doc_base(
        ruta, "REPORTE OFICIAL – ANÁLISIS DE INCIDENCIAS"
    )
    ec = estilos_cfg["celda"]
    ei = estilos_cfg["info"]
    cab = estilos_cfg["cabecera"]

    # Totales
    total = sum(t for _, t in por_gravedad)
    elementos.append(Paragraph(f"<b>Total de incidencias registradas:</b> {total}", ei))
    elementos.append(Spacer(1, 16))

    # Tabla por gravedad
    elementos.append(Paragraph("<b>DISTRIBUCIÓN POR GRAVEDAD</b>", ei))
    elementos.append(Spacer(1, 6))
    elementos.append(_tabla_std(por_gravedad, ["Gravedad", "Total"], [300, 200], colores_cfg, ec, estilo_cabecera=cab))
    elementos.append(Spacer(1, 16))

    # Tabla por estado
    elementos.append(Paragraph("<b>DISTRIBUCIÓN POR ESTADO</b>", ei))
    elementos.append(Spacer(1, 6))
    elementos.append(_tabla_std(por_estado, ["Estado", "Total"], [300, 200], colores_cfg, ec, estilo_cabecera=cab))
    elementos.append(Spacer(1, 16))

    # Tabla por mes
    if por_mes:
        elementos.append(Paragraph("<b>INCIDENCIAS POR MES (últimos 6 meses)</b>", ei))
        elementos.append(Spacer(1, 6))
        elementos.append(_tabla_std(por_mes, ["Mes", "Total"], [300, 200], colores_cfg, ec, estilo_cabecera=cab))

    _pie(elementos, estilos_cfg)
    doc.build(elementos)
    return ruta


# ─── REPORTE: PREVENTIVOS ────────────────────────────────────────────────────

def generar_pdf_preventivos(ventana, por_estado, por_mes):
    nombre_defecto = f"Reporte_Preventivos_{datetime.now().strftime('%Y%m%d')}.pdf"
    ventana.winfo_toplevel().iconbitmap(__import__("ui_helpers").RUTA_LOGO)
    ruta = filedialog.asksaveasfilename(
        parent=ventana, defaultextension=".pdf",
        initialfile=nombre_defecto,
        filetypes=[("Archivo PDF", "*.pdf")],
        title="Guardar reporte de preventivos"
    )
    if not ruta:
        return None

    doc, elementos, estilos_cfg, colores_cfg = _doc_base(
        ruta, "REPORTE OFICIAL – MANTENIMIENTOS PREVENTIVOS"
    )
    ec = estilos_cfg["celda"]
    ei = estilos_cfg["info"]
    cab = estilos_cfg["cabecera"]

    total = sum(t for _, t in por_estado)
    elementos.append(Paragraph(f"<b>Total de preventivos registrados:</b> {total}", ei))
    elementos.append(Spacer(1, 16))

    elementos.append(Paragraph("<b>DISTRIBUCIÓN POR ESTADO</b>", ei))
    elementos.append(Spacer(1, 6))
    elementos.append(_tabla_std(por_estado, ["Estado", "Total"], [300, 200], colores_cfg, ec, estilo_cabecera=cab))
    elementos.append(Spacer(1, 16))

    if por_mes:
        elementos.append(Paragraph("<b>COMPLETADOS VS VENCIDOS POR MES (últimos 6 meses)</b>", ei))
        elementos.append(Spacer(1, 6))
        elementos.append(_tabla_std(
            por_mes, ["Mes", "Completados", "Vencidos"], [200, 160, 130], colores_cfg, ec, estilo_cabecera=cab
        ))

    _pie(elementos, estilos_cfg)
    doc.build(elementos)
    return ruta


# ─── REPORTE: HISTORIAL CORRECTIVO COMPLETO ──────────────────────────────────

def generar_pdf_historial_completo(ventana, historial):
    if not historial:
        return None
    nombre_defecto = f"Historial_Completo_{datetime.now().strftime('%Y%m%d')}.pdf"
    ventana.winfo_toplevel().iconbitmap(__import__("ui_helpers").RUTA_LOGO)
    ruta = filedialog.asksaveasfilename(
        parent=ventana, defaultextension=".pdf",
        initialfile=nombre_defecto,
        filetypes=[("Archivo PDF", "*.pdf")],
        title="Guardar historial correctivo completo"
    )
    if not ruta:
        return None

    doc, elementos, estilos_cfg, colores_cfg = _doc_base(
        ruta, "REPORTE OFICIAL – HISTORIAL COMPLETO DE MANTENIMIENTOS CORRECTIVOS"
    )
    ec = estilos_cfg["celda"]
    ei = estilos_cfg["info"]
    cab = estilos_cfg["cabecera"]

    elementos.append(Paragraph(f"<b>Total de intervenciones:</b> {len(historial)}", ei))
    elementos.append(Spacer(1, 16))

    elementos.append(_tabla_std(
        historial,
        ["Activo", "Fecha Inicio", "Fecha Fin", "Descripción", "Productos"],
        [90, 72, 72, 180, 100],
        colores_cfg, ec, estilo_cabecera=cab
    ))

    _pie(elementos, estilos_cfg)
    doc.build(elementos)
    return ruta