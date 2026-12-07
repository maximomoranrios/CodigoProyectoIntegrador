"""Prepara la base de datos al iniciar la aplicación.

ESQUEMA es la única definición de las tablas. Al arrancar, actualizar_esquema():
  - crea la base de datos y las tablas que falten;
  - renombra la tabla antigua "registros" a "productos";
  - agrega las columnas y llaves foráneas que falten en tablas ya existentes
    (empleados.usuario/password_hash/rol, proveedores.idEmpleado, productos.idProveedor);
  - elimina todo lo de Almacenes (columna idAlmacen y tabla almacenes);
  - garantiza que exista un administrador con acceso (por defecto admin / 1234).
Se puede ejecutar varias veces: solo hace lo que falta y conserva los datos.
"""
import mysql.connector
from mysql.connector import Error

from conexionBD import CONFIG
from models.seguridad import hashear

ADMIN_USUARIO, ADMIN_PASSWORD_INICIAL = "admin", "1234"

ESQUEMA = {
    "empleados": (
        "idEmpleado INT AUTO_INCREMENT PRIMARY KEY",
        "nombre VARCHAR(100) NOT NULL",
        "puesto VARCHAR(50) NOT NULL",
        "telefono VARCHAR(20) NULL",
        "estatus ENUM('V','B') NOT NULL DEFAULT 'V'",
        "usuario VARCHAR(50) NULL UNIQUE",
        "password_hash VARCHAR(255) NULL",
        "rol ENUM('Administrador','Empleado') NOT NULL DEFAULT 'Empleado'",
    ),
    "proveedores": (
        "idProveedor INT AUTO_INCREMENT PRIMARY KEY",
        "nombre VARCHAR(100) NOT NULL",
        "telefono VARCHAR(20) NOT NULL",
        "correo VARCHAR(100) NULL",
        "idEmpleado INT NULL",
        "FOREIGN KEY (idEmpleado) REFERENCES empleados(idEmpleado)",
    ),
    "productos": (
        "id INT AUTO_INCREMENT PRIMARY KEY",
        "nombre_articulo VARCHAR(100) NOT NULL",
        "fecha_registro DATE NOT NULL",
        "observaciones VARCHAR(200) NULL",
        "marca VARCHAR(50) NULL",
        "descripcion VARCHAR(200) NULL",
        "tipo VARCHAR(50) NOT NULL",
        "modelo VARCHAR(50) NULL",
        "cantidad INT NOT NULL",
        "precio_venta DECIMAL(10,2) NOT NULL DEFAULT 0",
        "ubicacion VARCHAR(100) NULL",
        "estatus ENUM('V','B') NOT NULL DEFAULT 'V'",
        "idEmpleado INT NOT NULL",
        "idProveedor INT NULL",
        "FOREIGN KEY (idEmpleado) REFERENCES empleados(idEmpleado)",
        "FOREIGN KEY (idProveedor) REFERENCES proveedores(idProveedor)",
    ),
}

# Llaves foráneas que se agregan a tablas que ya existían (las nuevas ya las traen en ESQUEMA).
# Las columnas son NULL para no perder los registros anteriores; el formulario sí las exige.
LLAVES = (
    ("proveedores", "idEmpleado", "empleados", "idEmpleado"),
    ("productos", "idProveedor", "proveedores", "idProveedor"),
)


def _existe(cur, tabla, columna=None):
    sql = ("SELECT COUNT(*) FROM information_schema.{} WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s"
           .format("COLUMNS" if columna else "TABLES"))
    params = (CONFIG["database"], tabla)
    if columna:
        sql, params = sql + " AND COLUMN_NAME = %s", params + (columna,)
    cur.execute(sql, params)
    return cur.fetchone()[0] > 0


def _quitar_almacenes(cur):
    if _existe(cur, "productos", "idAlmacen"):
        cur.execute("SELECT CONSTRAINT_NAME FROM information_schema.KEY_COLUMN_USAGE "
                    "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'productos' AND COLUMN_NAME = 'idAlmacen' "
                    "AND REFERENCED_TABLE_NAME IS NOT NULL", (CONFIG["database"],))
        for (llave,) in cur.fetchall():
            cur.execute(f"ALTER TABLE productos DROP FOREIGN KEY `{llave}`")
        cur.execute("ALTER TABLE productos DROP COLUMN idAlmacen")
    cur.execute("DROP TABLE IF EXISTS almacenes")


def _asegurar_llaves(cur):
    for tabla, columna, ref_tabla, ref_columna in LLAVES:
        cur.execute("SELECT COUNT(*) FROM information_schema.KEY_COLUMN_USAGE "
                    "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s AND COLUMN_NAME = %s "
                    "AND REFERENCED_TABLE_NAME IS NOT NULL", (CONFIG["database"], tabla, columna))
        if cur.fetchone()[0] == 0:
            cur.execute(f"ALTER TABLE {tabla} ADD FOREIGN KEY ({columna}) "
                        f"REFERENCES {ref_tabla}({ref_columna})")


def _asegurar_administrador(cur):
    """Si no hay ningún administrador activo con usuario y contraseña, deja uno usable.

    Reutiliza (en este orden) la cuenta 'admin', el empleado 'Administrador' sin usuario
    (el que creaban las versiones anteriores) o crea uno nuevo. Con una base que ya tiene
    administradores no cambia nada."""
    cur.execute("SELECT COUNT(*) FROM empleados WHERE rol = 'Administrador' AND estatus = 'V' "
                "AND usuario IS NOT NULL AND password_hash IS NOT NULL")
    if cur.fetchone()[0] > 0:
        return
    clave = hashear(ADMIN_PASSWORD_INICIAL)
    for filtro, params in (("usuario = %s", (ADMIN_USUARIO,)),
                           ("usuario IS NULL AND nombre = %s", ("Administrador",))):
        cur.execute(f"SELECT idEmpleado FROM empleados WHERE {filtro} ORDER BY idEmpleado LIMIT 1", params)
        fila = cur.fetchone()
        if fila:
            cur.execute("UPDATE empleados SET usuario = %s, password_hash = %s, rol = 'Administrador', "
                        "estatus = 'V' WHERE idEmpleado = %s", (ADMIN_USUARIO, clave, fila[0]))
            return
    cur.execute("INSERT INTO empleados (nombre, puesto, usuario, password_hash, rol) "
                "VALUES ('Administrador', 'Administrador', %s, %s, 'Administrador')",
                (ADMIN_USUARIO, clave))


def actualizar_esquema():
    """Devuelve None si todo salió bien, o el texto del error."""
    try:
        conexion = mysql.connector.connect(**{k: v for k, v in CONFIG.items() if k != "database"})
        cur = conexion.cursor()
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{CONFIG['database']}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        conexion.database = CONFIG["database"]

        if _existe(cur, "registros") and not _existe(cur, "productos"):
            cur.execute("RENAME TABLE registros TO productos")
        for tabla, definiciones in ESQUEMA.items():
            cur.execute(f"CREATE TABLE IF NOT EXISTS {tabla} ({', '.join(definiciones)})")
            for definicion in definiciones:
                columna = definicion.split()[0]
                if columna != "FOREIGN" and not _existe(cur, tabla, columna):
                    cur.execute(f"ALTER TABLE {tabla} ADD COLUMN {definicion}")
        _asegurar_llaves(cur)
        _quitar_almacenes(cur)
        _asegurar_administrador(cur)
        conexion.commit()
        conexion.close()
        return None
    except Error as e:
        return str(e)
