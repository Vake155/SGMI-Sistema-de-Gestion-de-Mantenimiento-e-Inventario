class Empresa:
    # --- Modelo de la empresa que usa el sistema.

    def __init__(self, nombre_empresa: str):
        self.nombre_empresa = nombre_empresa

    def __repr__(self):
        return f"Empresa(nombre={self.nombre_empresa!r})"

    @property
    def nombre_empresa(self):
        return self._nombre_empresa

    @nombre_empresa.setter
    def nombre_empresa(self, valor):
        if not isinstance(valor, str):
            raise TypeError("El nombre de la empresa debe ser una cadena de texto.")
        valor = valor.strip()
        if not valor:
            raise ValueError("El nombre de la empresa no puede estar vacío.")
        if len(valor) > 120:
            raise ValueError("El nombre de la empresa no puede superar los 120 caracteres.")
        self._nombre_empresa = valor


class Producto:
    # --- Modelo de un producto del inventario.

    CAMPOS_OBLIGATORIOS = ("nombre",)

    def __init__(self, id_=None, nombre="", descripcion="", cantidad=0, codigo_barras=""):
        self.id           = id_
        self.nombre       = nombre
        self.descripcion  = descripcion
        self.cantidad     = cantidad
        self.codigo_barras = codigo_barras

    @property
    def cantidad(self):
        return self._cantidad

    @cantidad.setter
    def cantidad(self, valor):
        try:
            valor = int(valor)
        except (TypeError, ValueError):
            raise ValueError("La cantidad debe ser un número entero.")
        if valor < 0:
            raise ValueError("La cantidad no puede ser negativa.")
        self._cantidad = valor

    def esta_en_stock_critico(self, limite: int) -> bool:
        return self._cantidad <= limite

    def __repr__(self):
        return f"Producto(id={self.id}, nombre={self.nombre!r}, cantidad={self._cantidad})"


class Activo:
    # --- Modelo de un activo / equipo de la planta.

    def __init__(self, id_=None, nombre_maquina="", descripcion="",
                 anio=None, modelo="", n_serie="", kw=None, estado="Operativo"):
        self.id             = id_
        self.nombre_maquina = nombre_maquina
        self.descripcion    = descripcion
        self.anio           = anio
        self.modelo         = modelo
        self.n_serie        = n_serie
        self.kw             = kw
        self.estado         = estado

    def __repr__(self):
        return f"Activo(id={self.id}, nombre={self.nombre_maquina!r}, estado={self.estado!r})"


class Incidencia:
    # --- Modelo de una incidencia / fallo registrado

    GRAVEDADES = ("Leve", "Grave", "Muy Grave")
    ESTADOS    = ("Abierta", "En Proceso", "Esperando Repuesto", "Resuelta")

    def __init__(self, id_=None, nombre="", gravedad="Leve", descripcion="",
                 fecha="", estado="Abierta", personal_asignado=""):
        self.id                = id_
        self.nombre            = nombre
        self.gravedad          = gravedad
        self.descripcion       = descripcion
        self.fecha             = fecha
        self.estado            = estado
        self.personal_asignado = personal_asignado

    @property
    def gravedad(self):
        return self._gravedad

    @gravedad.setter
    def gravedad(self, valor):
        if valor not in self.GRAVEDADES:
            raise ValueError(f"Gravedad inválida. Opciones: {self.GRAVEDADES}")
        self._gravedad = valor

    @property
    def estado(self):
        return self._estado

    @estado.setter
    def estado(self, valor):
        if valor not in self.ESTADOS:
            raise ValueError(f"Estado inválido. Opciones: {self.ESTADOS}")
        self._estado = valor

    def esta_resuelta(self) -> bool:
        return self._estado == "Resuelta"

    def __repr__(self):
        return f"Incidencia(id={self.id}, nombre={self.nombre!r}, estado={self._estado!r})"
