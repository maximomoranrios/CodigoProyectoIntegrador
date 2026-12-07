from models.base_model import ModeloBase


class ProveedorModel(ModeloBase):
    TABLA = "proveedores"
    COL_ID = "idProveedor"
    COLUMNAS = ("nombre", "telefono", "correo", "idEmpleado")
    COLUMNAS_BUSQUEDA = ("nombre", "telefono", "correo", "empleado")
    LECTURA_EXTRA = {"empleado": "(SELECT e.nombre FROM empleados e WHERE e.idEmpleado = proveedores.idEmpleado)"}
