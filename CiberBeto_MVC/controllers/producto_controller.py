from controllers.base_controller import BaseController
from controllers.campos import Campo
from models.empleado_model import EmpleadoModel
from models.producto_model import ProductoModel
from models.proveedor_model import ProveedorModel

TIPOS_ARTICULO = ["Equipo", "Cable", "Accesorio", "Otro"]


class ProductoController(BaseController):
    MODELO = ProductoModel
    TITULO = "Productos"
    SINGULAR = "producto"
    RELACIONES = {"idEmpleado": EmpleadoModel, "idProveedor": ProveedorModel}
    CAMPO_RESPONSABLE = "idEmpleado"
    CAMPOS = (
        Campo("nombre_articulo", "Nombre Artículo", ejemplo="Teclado",
              ayuda="Escribe el nombre del artículo.", peso=61),
        Campo("fecha_registro", "Fecha Registro", "fecha", ejemplo="12/11/2026",
              ayuda="Fecha válida; no posterior a hoy.", encabezado="Fecha", peso=66),
        Campo("observaciones", "Observaciones", ejemplo="Sin novedades",
              ayuda="Indica si existe alguna novedad.", max_len=200, peso=90),
        Campo("marca", "Marca", ejemplo="Marca A", max_len=50,
              ayuda="Escribe la marca del artículo.", peso=52),
        Campo("descripcion", "Descripción", ejemplo="Teclado USB", max_len=200,
              ayuda="Describe el artículo.", peso=74),
        Campo("tipo", "Tipo", "catalogo", ejemplo="Equipo", columna=1,
              ayuda="Selecciona un tipo del catálogo.", opciones=TIPOS_ARTICULO, peso=60),
        Campo("modelo", "Modelo", ejemplo="T-100", columna=1, max_len=50,
              ayuda="Escribe el modelo del artículo.", peso=50),
        Campo("cantidad", "Cantidad", "entero", ejemplo="10", columna=1, minimo=1,
              ayuda="Solo enteros mayores que 0.", peso=59),
        Campo("precio_venta", "Precio Venta", "decimal", ejemplo="250.00", columna=1,
              ayuda="Mayor que 0; máximo 2 decimales.", encabezado="Precio", peso=65),
        Campo("ubicacion", "Ubicación", ejemplo="Estante A-3", columna=1, max_len=100,
              ayuda="Indica dónde se guarda el artículo.", peso=64),
        Campo("idProveedor", "Proveedor", "lista", columna=0, en_tabla=False,
              ayuda="Selecciona quién surte el producto."),
        Campo("idEmpleado", "Empleado", "lista", columna=1, en_tabla=False, solo_admin=True,
              ayuda="Selecciona quién registra el producto."),
        Campo("proveedor", "Proveedor", en_formulario=False, peso=72),
        Campo("empleado", "Empleado", en_formulario=False, peso=76),
        Campo("estatus", "Estatus", "estatus", en_formulario=False, peso=51),
    )
