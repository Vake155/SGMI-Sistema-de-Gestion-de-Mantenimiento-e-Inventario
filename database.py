import sqlite3
import os
import logging
from models import Empresa

logging.basicConfig(level=logging.ERROR,
                    format="%(asctime)s [%(levelname)s] %(message)s")

import sys
if getattr(sys, "frozen", False):
    _BASE = os.path.dirname(sys.executable)
else:
    _BASE = os.path.dirname(os.path.abspath(__file__))
_RUTA_DATOS = os.path.join(_BASE, "data")
os.makedirs(_RUTA_DATOS, exist_ok=True)
RUTA_DB = os.path.join(_RUTA_DATOS, "empresa.db")

def _conectar():
    """Devuelve una conexión con foreign keys activadas."""
    conn = sqlite3.connect(RUTA_DB)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def inicializar_db():
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS empresa (
                id INTEGER PRIMARY KEY,
                nombre_empresa TEXT
            )
            """)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS inventario (
                id INTEGER PRIMARY KEY,
                nombre_producto TEXT NOT NULL,
                descripcion TEXT,
                cantidad INTEGER NOT NULL DEFAULT 0,
                codigo_barras TEXT
                )
                """)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS incidencias (
                id INTEGER PRIMARY KEY,
                nombre_incidencia TEXT NOT NULL,
                gravedad TEXT,
                descripcion TEXT,
                fecha TEXT,
                estado TEXT,
                personal_asignado TEXT
                )
                """)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS mantenimientos_preventivos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                equipo TEXT NOT NULL,
                descripcion TEXT,
                frecuencia TEXT,
                fecha_ultima TEXT,
                fecha_proxima TEXT,
                estado TEXT,
                activa INTEGER DEFAULT 1
                )
                """)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS inventario_ae (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_maquina TEXT NOT NULL,
                descripcion TEXT,
                anio INTEGER,
                modelo TEXT,
                n_serie TEXT,
                kw REAL,
                estado TEXT DEFAULT 'Operativo'
                )
                """)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS mantenimientos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_activo INTEGER,
                descripcion TEXT NOT NULL,
                fecha_inicio TEXT,
                fecha_fin TEXT,
                productos_usados TEXT,
                FOREIGN KEY (id_activo) REFERENCES inventario_ae(id)
                )
                """)
    except sqlite3.Error as e:
        logging.error("Error inicializando la base de data: %s", e)
        raise


def guardar_datos(empresa):
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM empresa")
            cursor.execute("""
                INSERT INTO empresa (id, nombre_empresa)
                VALUES (1, ?)
            """, (empresa.nombre_empresa,))
    except sqlite3.Error as e:
        logging.error("Error guardando data de empresa: %s", e)
        raise


def cargar_datos():
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT nombre_empresa FROM empresa WHERE id = 1")
            fila = cursor.fetchone()
        if not fila:
            return None
        return Empresa(fila[0])
    except sqlite3.Error as e:
        logging.error("Error cargando data de empresa: %s", e)
        return None


def crear_tabla_configuracion(empresa):
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS configuracion (
                    clave TEXT PRIMARY KEY,
                    valor TEXT
                )
            """)
            valores_defecto = {
                "tema": "claro",
                "limite_stock": "3",
                "confirmaciones": "1",
                "empresa": empresa.nombre_empresa,
            }
            for clave, valor in valores_defecto.items():
                cursor.execute("""
                    INSERT OR IGNORE INTO configuracion (clave, valor)
                    VALUES (?, ?)
                """, (clave, valor))
    except sqlite3.Error as e:
        logging.error("Error creando tabla de configuracion: %s", e)
        raise


def obtener_config(clave):
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT valor FROM configuracion WHERE clave = ?", (clave,))
            resultado = cursor.fetchone()
        return resultado[0] if resultado else None
    except sqlite3.Error as e:
        logging.error("Error obteniendo configuracion '%s': %s", clave, e)
        return None


def guardar_config(clave, valor):
    try:
        with _conectar() as conn:
            conn.execute("""
                UPDATE configuracion
                   SET valor = ?
                 WHERE clave = ?
            """, (str(valor), clave))
    except sqlite3.Error as e:
        logging.error("Error guardando configuracion '%s': %s", clave, e)
        raise


def obtener_limite_stock():
    valor = obtener_config("limite_stock")
    if valor is None:
        return 3
    try:
        return int(valor)
    except (ValueError, TypeError):
        return 3


# ─── REPOSITORIO: Inventario ──────────────────────────────────────────────────

def existe_producto_con_nombre(nombre: str, excluir_id=None) -> bool:
    """Devuelve True si ya existe un producto con ese nombre (ignorando mayúsculas)."""
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            if excluir_id is not None:
                cursor.execute(
                    "SELECT 1 FROM inventario WHERE LOWER(nombre_producto) = LOWER(?) AND id != ?",
                    (nombre.strip(), excluir_id)
                )
            else:
                cursor.execute(
                    "SELECT 1 FROM inventario WHERE LOWER(nombre_producto) = LOWER(?)",
                    (nombre.strip(),)
                )
            return cursor.fetchone() is not None
    except sqlite3.Error as e:
        logging.error("Error comprobando duplicado de producto: %s", e)
        return False


def existe_activo_identico(nombre: str, descripcion: str, anio, modelo: str,
                           n_serie: str, kw, excluir_id=None) -> bool:
    """Devuelve True si ya existe un activo con TODOS los campos iguales."""
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            query = """
                SELECT 1 FROM inventario_ae
                 WHERE LOWER(nombre_maquina) = LOWER(?)
                   AND LOWER(COALESCE(descripcion,'')) = LOWER(COALESCE(?,''))
                   AND COALESCE(anio,'')    = COALESCE(?,'')
                   AND LOWER(COALESCE(modelo,''))   = LOWER(COALESCE(?,''))
                   AND LOWER(COALESCE(n_serie,''))  = LOWER(COALESCE(?,''))
                   AND COALESCE(kw,'')     = COALESCE(?,'')
            """
            params = [nombre, descripcion, anio, modelo, n_serie, kw]
            if excluir_id is not None:
                query += " AND id != ?"
                params.append(excluir_id)
            cursor.execute(query, params)
            return cursor.fetchone() is not None
    except sqlite3.Error as e:
        logging.error("Error comprobando duplicado de activo: %s", e)
        return False


def obtener_productos(filtro=""):
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            if filtro:
                cursor.execute("""
                    SELECT id, nombre_producto, descripcion, cantidad, codigo_barras
                      FROM inventario WHERE nombre_producto LIKE ?
                """, ('%' + filtro + '%',))
            else:
                cursor.execute("""
                    SELECT id, nombre_producto, descripcion, cantidad, codigo_barras
                      FROM inventario
                """)
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error obteniendo productos: %s", e)
        return []


def obtener_producto_por_id(id_producto):
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT nombre_producto, descripcion, cantidad, codigo_barras
                  FROM inventario WHERE id=?
            """, (id_producto,))
            return cursor.fetchone()
    except sqlite3.Error as e:
        logging.error("Error obteniendo producto %s: %s", id_producto, e)
        return None


def insertar_producto(nombre, descripcion, cantidad, codigo):
    try:
        with _conectar() as conn:
            conn.execute("""
                INSERT INTO inventario (nombre_producto, descripcion, cantidad, codigo_barras)
                VALUES (?, ?, ?, ?)
            """, (nombre, descripcion, cantidad, codigo))
    except sqlite3.Error as e:
        logging.error("Error insertando producto: %s", e)
        raise


def actualizar_producto(id_producto, nombre, descripcion, cantidad, codigo):
    try:
        with _conectar() as conn:
            conn.execute("""
                UPDATE inventario
                   SET nombre_producto=?, descripcion=?, cantidad=?, codigo_barras=?
                 WHERE id=?
            """, (nombre, descripcion, cantidad, codigo, id_producto))
    except sqlite3.Error as e:
        logging.error("Error actualizando producto %s: %s", id_producto, e)
        raise


def eliminar_producto_db(id_producto):
    try:
        with _conectar() as conn:
            conn.execute("DELETE FROM inventario WHERE id = ?", (id_producto,))
    except sqlite3.Error as e:
        logging.error("Error eliminando producto %s: %s", id_producto, e)
        raise


def modificar_cantidad_producto(id_producto, cambio):
    try:
        with _conectar() as conn:
            conn.execute("""
                UPDATE inventario
                   SET cantidad = MAX(0, cantidad + ?)
                 WHERE id = ?
            """, (cambio, id_producto))
    except sqlite3.Error as e:
        logging.error("Error modificando cantidad del producto %s: %s", id_producto, e)
        raise


# ─── REPOSITORIO: Activos / Equipos ──────────────────────────────────────────

def obtener_activos(filtro=""):
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            if filtro:
                cursor.execute("""
                    SELECT id, nombre_maquina, descripcion, anio, modelo, n_serie, kw
                      FROM inventario_ae WHERE nombre_maquina LIKE ?
                """, ('%' + filtro + '%',))
            else:
                cursor.execute("""
                    SELECT id, nombre_maquina, descripcion, anio, modelo, n_serie, kw
                      FROM inventario_ae
                """)
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error obteniendo activos: %s", e)
        return []


def obtener_activo_por_id(id_activo):
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT nombre_maquina, descripcion, anio, modelo, n_serie, kw
                  FROM inventario_ae WHERE id=?
            """, (id_activo,))
            return cursor.fetchone()
    except sqlite3.Error as e:
        logging.error("Error obteniendo activo %s: %s", id_activo, e)
        return None


def insertar_activo(nombre, descripcion, anio, modelo, n_serie, kw):
    try:
        with _conectar() as conn:
            conn.execute("""
                INSERT INTO inventario_ae
                    (nombre_maquina, descripcion, anio, modelo, n_serie, kw)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (nombre, descripcion, anio, modelo, n_serie, kw))
    except sqlite3.Error as e:
        logging.error("Error insertando activo: %s", e)
        raise


def actualizar_activo(id_activo, nombre, descripcion, anio, modelo, n_serie, kw):
    try:
        with _conectar() as conn:
            conn.execute("""
                UPDATE inventario_ae
                   SET nombre_maquina=?, descripcion=?, anio=?,
                       modelo=?, n_serie=?, kw=?
                 WHERE id=?
            """, (nombre, descripcion, anio, modelo, n_serie, kw, id_activo))
    except sqlite3.Error as e:
        logging.error("Error actualizando activo %s: %s", id_activo, e)
        raise


def eliminar_activo_db(id_activo):
    try:
        with _conectar() as conn:
            conn.execute("DELETE FROM inventario_ae WHERE id = ?", (id_activo,))
    except sqlite3.Error as e:
        logging.error("Error eliminando activo %s: %s", id_activo, e)
        raise


def obtener_lista_activos_simple():
    """Devuelve lista de (id, nombre_maquina) para combos."""
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre_maquina FROM inventario_ae")
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error obteniendo lista de activos: %s", e)
        return []


# ─── REPOSITORIO: Incidencias ─────────────────────────────────────────────────

def obtener_incidencias(filtro="", solo_pendientes=False):
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            query = """SELECT id, nombre_incidencia, gravedad, descripcion,
                              fecha, estado, personal_asignado
                         FROM incidencias WHERE 1=1"""
            params = []
            if filtro:
                query += " AND nombre_incidencia LIKE ?"
                params.append('%' + filtro + '%')
            if solo_pendientes:
                query += " AND estado != 'Resuelta'"
            cursor.execute(query, params)
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error obteniendo incidencias: %s", e)
        return []


def obtener_incidencia_por_id(id_inc):
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT nombre_incidencia, gravedad, descripcion,
                       fecha, estado, personal_asignado
                  FROM incidencias WHERE id=?
            """, (id_inc,))
            return cursor.fetchone()
    except sqlite3.Error as e:
        logging.error("Error obteniendo incidencia %s: %s", id_inc, e)
        return None


def insertar_incidencia(nombre, gravedad, descripcion, fecha, estado, personal):
    try:
        with _conectar() as conn:
            conn.execute("""
                INSERT INTO incidencias
                    (nombre_incidencia, gravedad, descripcion, fecha, estado, personal_asignado)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (nombre, gravedad, descripcion, fecha, estado, personal))
    except sqlite3.Error as e:
        logging.error("Error insertando incidencia: %s", e)
        raise


def actualizar_incidencia(id_inc, nombre, gravedad, descripcion, fecha, estado, personal):
    try:
        with _conectar() as conn:
            conn.execute("""
                UPDATE incidencias
                   SET nombre_incidencia=?, gravedad=?, descripcion=?,
                       fecha=?, estado=?, personal_asignado=?
                 WHERE id=?
            """, (nombre, gravedad, descripcion, fecha, estado, personal, id_inc))
    except sqlite3.Error as e:
        logging.error("Error actualizando incidencia %s: %s", id_inc, e)
        raise


def eliminar_incidencia_db(id_inc):
    try:
        with _conectar() as conn:
            conn.execute("DELETE FROM incidencias WHERE id = ?", (id_inc,))
    except sqlite3.Error as e:
        logging.error("Error eliminando incidencia %s: %s", id_inc, e)
        raise


# ─── REPOSITORIO: Mantenimiento Correctivo ────────────────────────────────────

def obtener_lista_productos_simple():
    """Devuelve lista de (id, nombre, cantidad) para combos."""
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre_producto, cantidad FROM inventario")
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error obteniendo lista de productos: %s", e)
        return []


def registrar_mantenimiento_correctivo(id_activo, descripcion,
                                       fecha_inicio, fecha_fin,
                                       lista_productos_usados):
    """
    Registra el mantenimiento y descuenta stock en una transaccion atomica.
    lista_productos_usados: [(id_producto, nombre_texto, cantidad), ...]
    """
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            texto_productos = []
            for id_producto, nombre_texto, cantidad in lista_productos_usados:
                cursor.execute("""
                    UPDATE inventario
                       SET cantidad = MAX(0, cantidad - ?)
                     WHERE id = ?
                """, (cantidad, id_producto))
                texto_productos.append(f"{nombre_texto} ({cantidad})")

            cursor.execute("""
                INSERT INTO mantenimientos
                    (id_activo, descripcion, fecha_inicio, fecha_fin, productos_usados)
                VALUES (?, ?, ?, ?, ?)
            """, (id_activo, descripcion, fecha_inicio, fecha_fin,
                  ", ".join(texto_productos)))

            cursor.execute("""
                UPDATE inventario_ae SET estado = 'Operativo' WHERE id = ?
            """, (id_activo,))

    except sqlite3.Error as e:
        logging.error("Error registrando mantenimiento correctivo: %s", e)
        raise


def obtener_historial_correctivo(id_activo):
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT fecha_inicio, fecha_fin, descripcion, productos_usados
                  FROM mantenimientos
                 WHERE id_activo = ?
                 ORDER BY fecha_inicio DESC
            """, (id_activo,))
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error obteniendo historial de activo %s: %s", id_activo, e)
        return []


# ─── REPOSITORIO: Mantenimiento Preventivo ────────────────────────────────────

def obtener_preventivos():
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, nombre, frecuencia, fecha_proxima, estado, activa
                  FROM mantenimientos_preventivos
                 ORDER BY
                       CASE estado
                           WHEN 'Vencido'    THEN 1
                           WHEN 'Pendiente'  THEN 2
                           WHEN 'Completado' THEN 3
                           ELSE 4
                       END,
                       fecha_proxima ASC
            """)
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error obteniendo preventivos: %s", e)
        return []


def obtener_preventivo_por_id(id_prev):
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, nombre, equipo, descripcion, frecuencia,
                       fecha_ultima, fecha_proxima, estado, activa
                  FROM mantenimientos_preventivos WHERE id=?
            """, (id_prev,))
            return cursor.fetchone()
    except sqlite3.Error as e:
        logging.error("Error obteniendo preventivo %s: %s", id_prev, e)
        return None


def insertar_preventivo(nombre, equipo, descripcion, frecuencia,
                        fecha_ultima, fecha_proxima, estado):
    try:
        with _conectar() as conn:
            conn.execute("""
                INSERT INTO mantenimientos_preventivos
                    (nombre, equipo, descripcion, frecuencia,
                     fecha_ultima, fecha_proxima, estado, activa)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """, (nombre, equipo, descripcion, frecuencia,
                  fecha_ultima, fecha_proxima, estado))
    except sqlite3.Error as e:
        logging.error("Error insertando preventivo: %s", e)
        raise


def actualizar_preventivo(id_prev, nombre, equipo, descripcion, frecuencia,
                          fecha_ultima, fecha_proxima, estado):
    try:
        with _conectar() as conn:
            conn.execute("""
                UPDATE mantenimientos_preventivos
                   SET nombre=?, equipo=?, descripcion=?, frecuencia=?,
                       fecha_ultima=?, fecha_proxima=?, estado=?
                 WHERE id=?
            """, (nombre, equipo, descripcion, frecuencia,
                  fecha_ultima, fecha_proxima, estado, id_prev))
    except sqlite3.Error as e:
        logging.error("Error actualizando preventivo %s: %s", id_prev, e)
        raise


def eliminar_preventivo_db(id_prev):
    try:
        with _conectar() as conn:
            conn.execute("DELETE FROM mantenimientos_preventivos WHERE id = ?", (id_prev,))
    except sqlite3.Error as e:
        logging.error("Error eliminando preventivo %s: %s", id_prev, e)
        raise


def cambiar_activa_preventivo(id_prev, activa: int):
    try:
        with _conectar() as conn:
            conn.execute("""
                UPDATE mantenimientos_preventivos SET activa = ? WHERE id = ?
            """, (activa, id_prev))
    except sqlite3.Error as e:
        logging.error("Error cambiando estado activa de preventivo %s: %s", id_prev, e)
        raise


def actualizar_estados_preventivos(fecha_hoy: str):
    """Marca como Vencidos los preventivos cuya fecha_proxima ya paso."""
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE mantenimientos_preventivos
                   SET estado = 'Vencido'
                 WHERE estado = 'Pendiente' AND activa = 1 AND fecha_proxima < ?
            """, (fecha_hoy,))
            cursor.execute("""
                UPDATE mantenimientos_preventivos
                   SET estado = 'Pendiente'
                 WHERE estado = 'Completado' AND activa = 1 AND fecha_proxima <= ?
            """, (fecha_hoy,))
    except sqlite3.Error as e:
        logging.error("Error actualizando estados de preventivos: %s", e)


def completar_preventivo(id_prev, fecha_ultima, fecha_proxima):
    try:
        with _conectar() as conn:
            conn.execute("""
                UPDATE mantenimientos_preventivos
                   SET estado='Completado', fecha_ultima=?, fecha_proxima=?
                 WHERE id=?
            """, (fecha_ultima, fecha_proxima, id_prev))
    except sqlite3.Error as e:
        logging.error("Error completando preventivo %s: %s", id_prev, e)
        raise


# ─── REPORTES ─────────────────────────────────────────────────────────────────

def activo_que_mas_falla():
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT ia.nombre_maquina, COUNT(m.id) as total_fallos
                  FROM mantenimientos m
                  JOIN inventario_ae ia ON m.id_activo = ia.id
                 GROUP BY m.id_activo
                 ORDER BY total_fallos DESC
                 LIMIT 1
            """)
            return cursor.fetchone()
    except sqlite3.Error as e:
        logging.error("Error calculando activo que mas falla: %s", e)
        return None

def total_mantenimientos_mes():
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*)
                  FROM mantenimientos
                 WHERE strftime('%Y-%m', fecha_inicio) = strftime('%Y-%m', 'now')
            """)
            return cursor.fetchone()[0]
    except sqlite3.Error as e:
        logging.error("Error calculando total de mantenimientos del mes: %s", e)
        return 0


def productos_bajo_stock(limite_stock):
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT nombre_producto, cantidad, descripcion, codigo_barras
                  FROM inventario
                 WHERE cantidad <= ?
                 ORDER BY cantidad ASC
            """, (limite_stock,))
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error obteniendo productos bajo stock: %s", e)
        return []

# ─── REPORTES AMPLIADOS ───────────────────────────────────────────────────────

def incidencias_por_gravedad() -> list:
    """Devuelve [(gravedad, total)] ordenado por total desc."""
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT gravedad, COUNT(*) as total
                  FROM incidencias
                 GROUP BY gravedad
                 ORDER BY total DESC
            """)
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error en incidencias_por_gravedad: %s", e)
        return []


def incidencias_por_mes(meses: int = 6) -> list:
    """Devuelve [(mes_año, total)] de los últimos N meses."""
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT strftime('%Y-%m', fecha) as mes, COUNT(*) as total
                  FROM incidencias
                 WHERE fecha >= date('now', ?)
                 GROUP BY mes
                 ORDER BY mes ASC
            """, (f"-{meses} months",))
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error en incidencias_por_mes: %s", e)
        return []


def incidencias_por_estado() -> list:
    """Devuelve [(estado, total)]."""
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT estado, COUNT(*) as total
                  FROM incidencias
                 GROUP BY estado
                 ORDER BY total DESC
            """)
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error en incidencias_por_estado: %s", e)
        return []


def preventivos_por_estado() -> list:
    """Devuelve [(estado, total)] de preventivos activos."""
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT estado, COUNT(*) as total
                  FROM mantenimientos_preventivos
                 WHERE activa = 1
                 GROUP BY estado
                 ORDER BY total DESC
            """)
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error en preventivos_por_estado: %s", e)
        return []


def preventivos_completados_por_mes(meses: int = 6) -> list:
    """Devuelve [(mes_año, completados, vencidos)] de los últimos N meses."""
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT strftime('%Y-%m', fecha_ultima) as mes,
                       SUM(CASE WHEN estado = 'Completado' THEN 1 ELSE 0 END) as completados,
                       SUM(CASE WHEN estado = 'Vencido'    THEN 1 ELSE 0 END) as vencidos
                  FROM mantenimientos_preventivos
                 WHERE activa = 1
                   AND fecha_ultima >= date('now', ?)
                 GROUP BY mes
                 ORDER BY mes ASC
            """, (f"-{meses} months",))
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error en preventivos_completados_por_mes: %s", e)
        return []


def historial_todos_activos() -> list:
    """Devuelve historial completo con nombre del activo."""
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT ia.nombre_maquina, m.fecha_inicio, m.fecha_fin,
                       m.descripcion, m.productos_usados
                  FROM mantenimientos m
                  JOIN inventario_ae ia ON m.id_activo = ia.id
                 ORDER BY m.fecha_inicio DESC
            """)
            return cursor.fetchall()
    except sqlite3.Error as e:
        logging.error("Error en historial_todos_activos: %s", e)
        return []


def activo_mas_tiempo_reparacion():
    try:
        with _conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT ia.nombre_maquina,
                       ROUND(SUM(julianday(fecha_fin) - julianday(fecha_inicio)), 1) as dias_total
                  FROM mantenimientos m
                  JOIN inventario_ae ia ON m.id_activo = ia.id
                 WHERE fecha_fin IS NOT NULL
                 GROUP BY m.id_activo
                 ORDER BY dias_total DESC
                 LIMIT 1
            """)
            return cursor.fetchone()
    except sqlite3.Error as e:
        logging.error("Error en activo_mas_tiempo_reparacion: %s", e)
        return None


# ─── BACKUP AUTOMÁTICO ────────────────────────────────────────────────────────

def backup_automatico_arranque():
    """
    Hace una copia de seguridad al arrancar.
    Guarda máximo 7 backups de arranque, eliminando el más antiguo si se supera.
    """
    import shutil
    from datetime import datetime as _dt
    try:
        if not os.path.exists(RUTA_DB):
            return
        carpeta = os.path.join(os.path.dirname(RUTA_DB), "backups", "auto")
        os.makedirs(carpeta, exist_ok=True)

        fecha = _dt.now().strftime("%Y%m%d_%H%M%S")
        destino = os.path.join(carpeta, f"auto_arranque_{fecha}.db")
        shutil.copy2(RUTA_DB, destino)

        # Mantener solo los 7 más recientes
        backups = sorted([
            os.path.join(carpeta, f) for f in os.listdir(carpeta)
            if f.startswith("auto_arranque_") and f.endswith(".db")
        ])
        while len(backups) > 7:
            os.remove(backups.pop(0))

    except Exception as e:
        logging.error("Error en backup automático de arranque: %s", e)
