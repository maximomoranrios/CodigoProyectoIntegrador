from mysql.connector import Error

from conexionBD import conectar


class ErrorBD(Exception):
    pass


def ejecutar(sql, params=(), consulta=False):
    """Ejecuta una sentencia SQL parametrizada.

    - consulta=True  -> devuelve todas las filas (SELECT).
    - consulta=False -> hace commit y devuelve el último id insertado.
    Siempre cierra la conexión. Lanza ErrorBD si algo falla.
    """
    conexion = conectar()
    if conexion is None:
        raise ErrorBD("No se pudo conectar a la base de datos.")
    try:
        cursor = conexion.cursor()
        cursor.execute(sql, params)
        if consulta:
            return cursor.fetchall()
        conexion.commit()
        return cursor.lastrowid
    except Error as e:
        conexion.rollback()
        if getattr(e, "errno", None) == 1451:   # llave foránea: tiene datos relacionados
            raise ErrorBD("No se puede eliminar porque tiene información relacionada.") from e
        raise ErrorBD(str(e)) from e
    finally:
        conexion.close()


def _escapar_like(texto):
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class ModeloBase:
    """CRUD genérico. Cada tabla solo declara sus columnas.

    TABLA              nombre de la tabla
    COL_ID             columna llave primaria
    COLUMNAS           columnas editables, en el orden en que se muestran
    COLUMNAS_BUSQUEDA  columnas en las que busca el buscador
    EXTRAS_INSERT      valores fijos que se agregan solo al insertar
    COL_ESTATUS        columna de estatus ("V" vigente / "B" baja), o None si la tabla no la tiene
    LECTURA_EXTRA      {nombre: expresión SQL} columnas solo de lectura (ej. el nombre de un empleado)
    """
    TABLA = ""
    COL_ID = "id"
    COLUMNAS = ()
    COLUMNAS_BUSQUEDA = ()
    EXTRAS_INSERT = {}
    COL_ESTATUS = None
    LECTURA_EXTRA = {}

    @classmethod
    def _columnas_lectura(cls):
        extra = (cls.COL_ESTATUS,) if cls.COL_ESTATUS else ()
        return (cls.COL_ID,) + tuple(cls.COLUMNAS) + extra + tuple(cls.LECTURA_EXTRA)

    @classmethod
    def _select(cls):
        return ", ".join(f"{cls.LECTURA_EXTRA[c]} AS {c}" if c in cls.LECTURA_EXTRA else c
                         for c in cls._columnas_lectura())

    @classmethod
    def _fila_a_dict(cls, fila):
        return dict(zip(cls._columnas_lectura(), fila))

    @classmethod
    def listar(cls, filtro="", estatus=None):
        sql = f"SELECT {cls._select()} FROM {cls.TABLA}"
        condiciones_sql, params = [], []
        if estatus and cls.COL_ESTATUS:
            condiciones_sql.append(f"{cls.COL_ESTATUS} = %s")
            params.append(estatus)
        filtro = (filtro or "").strip()
        if filtro and cls.COLUMNAS_BUSQUEDA:
            condiciones = [f"CAST({cls.LECTURA_EXTRA.get(c, c)} AS CHAR) LIKE %s"
                           for c in cls.COLUMNAS_BUSQUEDA]
            params += [f"%{_escapar_like(filtro)}%" for _ in cls.COLUMNAS_BUSQUEDA]
            condiciones_sql.append("(" + " OR ".join(condiciones) + ")")
        if condiciones_sql:
            sql += " WHERE " + " AND ".join(condiciones_sql)
        sql += f" ORDER BY {cls.COL_ID}"
        return [cls._fila_a_dict(f) for f in ejecutar(sql, tuple(params), consulta=True)]

    @classmethod
    def obtener(cls, id_):
        sql = f"SELECT {cls._select()} FROM {cls.TABLA} WHERE {cls.COL_ID} = %s"
        filas = ejecutar(sql, (id_,), consulta=True)
        return cls._fila_a_dict(filas[0]) if filas else None

    @classmethod
    def insertar(cls, valores):
        datos = {c: valores[c] for c in cls.COLUMNAS}
        datos.update(cls.EXTRAS_INSERT)
        columnas = ", ".join(datos)
        marcas = ", ".join(["%s"] * len(datos))
        sql = f"INSERT INTO {cls.TABLA} ({columnas}) VALUES ({marcas})"
        return ejecutar(sql, tuple(datos.values()))

    @classmethod
    def actualizar(cls, id_, valores):
        asignaciones = ", ".join(f"{c} = %s" for c in cls.COLUMNAS)
        sql = f"UPDATE {cls.TABLA} SET {asignaciones} WHERE {cls.COL_ID} = %s"
        ejecutar(sql, tuple(valores[c] for c in cls.COLUMNAS) + (id_,))

    @classmethod
    def eliminar(cls, id_):
        ejecutar(f"DELETE FROM {cls.TABLA} WHERE {cls.COL_ID} = %s", (id_,))

    @classmethod
    def cambiar_estatus(cls, id_, estatus):
        ejecutar(f"UPDATE {cls.TABLA} SET {cls.COL_ESTATUS} = %s WHERE {cls.COL_ID} = %s", (estatus, id_))
