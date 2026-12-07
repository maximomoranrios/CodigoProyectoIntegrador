from models.base_model import ModeloBase, ejecutar


class EmpleadoModel(ModeloBase):
    TABLA = "empleados"
    COL_ID = "idEmpleado"
    # password_hash se guarda con las demás columnas pero nunca se busca ni se muestra.
    COLUMNAS = ("nombre", "puesto", "telefono", "usuario", "rol", "password_hash")
    COLUMNAS_BUSQUEDA = ("nombre", "puesto", "telefono", "usuario", "rol")
    COL_ESTATUS = "estatus"

    @staticmethod
    def por_usuario(usuario):
        """Datos de acceso del empleado con ese usuario, o None."""
        filas = ejecutar("SELECT idEmpleado, nombre, rol, password_hash, estatus "
                         "FROM empleados WHERE usuario = %s", (usuario,), consulta=True)
        if not filas:
            return None
        return dict(zip(("idEmpleado", "nombre", "rol", "password_hash", "estatus"), filas[0]))

    @staticmethod
    def usuario_existe(usuario, excepto_id=None):
        filas = ejecutar("SELECT COUNT(*) FROM empleados WHERE usuario = %s AND idEmpleado <> %s",
                         (usuario, excepto_id or 0), consulta=True)
        return filas[0][0] > 0
