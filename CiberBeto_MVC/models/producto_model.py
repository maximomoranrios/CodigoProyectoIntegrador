from models.base_model import ModeloBase


class ProductoModel(ModeloBase):
    TABLA = "productos"
    COL_ID = "id"
    COLUMNAS = ("nombre_articulo", "fecha_registro", "observaciones", "marca",
                "descripcion", "tipo", "modelo", "cantidad", "precio_venta", "ubicacion",
                "idEmpleado", "idProveedor")
    COLUMNAS_BUSQUEDA = ("nombre_articulo", "observaciones", "marca",
                         "descripcion", "tipo", "modelo", "ubicacion", "proveedor", "empleado")
    COL_ESTATUS = "estatus"
    LECTURA_EXTRA = {
        "proveedor": "(SELECT p.nombre FROM proveedores p WHERE p.idProveedor = productos.idProveedor)",
        "empleado": "(SELECT e.nombre FROM empleados e WHERE e.idEmpleado = productos.idEmpleado)",
    }
