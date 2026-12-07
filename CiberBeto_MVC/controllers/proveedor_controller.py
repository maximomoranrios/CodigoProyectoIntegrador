from controllers.base_controller import BaseController
from controllers.campos import Campo
from models.empleado_model import EmpleadoModel
from models.proveedor_model import ProveedorModel


class ProveedorController(BaseController):
    MODELO = ProveedorModel
    TITULO = "Proveedores"
    SINGULAR = "proveedor"
    RELACIONES = {"idEmpleado": EmpleadoModel}
    CAMPO_RESPONSABLE = "idEmpleado"
    CAMPOS = (
        Campo("nombre", "Nombre", ejemplo="Distribuidora Norte",
              ayuda="Escribe el nombre del proveedor.", peso=3),
        Campo("telefono", "Teléfono", "telefono", ejemplo="618 123 4567",
              ayuda="De 7 a 20 caracteres: números, + - ( ).", peso=2),
        Campo("correo", "Correo", "correo", ejemplo="ventas@proveedor.com",
              ayuda="Formato: nombre@dominio.com", peso=3),
        Campo("idEmpleado", "Empleado", "lista", columna=1, en_tabla=False, solo_admin=True,
              ayuda="Selecciona quién registra al proveedor."),
        Campo("empleado", "Empleado", en_formulario=False, peso=2),
    )
