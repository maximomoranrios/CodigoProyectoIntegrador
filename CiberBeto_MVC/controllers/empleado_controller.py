from controllers import sesion
from controllers.base_controller import BaseController
from controllers.campos import Campo
from controllers.sesion import ErrorPermiso, ROLES
from models import seguridad
from models.empleado_model import EmpleadoModel


class EmpleadoController(BaseController):
    """Empleados = cuentas de acceso: usuario, contraseña y rol (ver controllers/sesion.py)."""
    MODELO = EmpleadoModel
    TITULO = "Empleados"
    SINGULAR = "empleado"
    CAMPOS = (
        Campo("nombre", "Nombre", ejemplo="Juan Pérez",
              ayuda="Escribe el nombre completo.", peso=3),
        Campo("puesto", "Puesto", ejemplo="Cajero", max_len=50,
              ayuda="Escribe el puesto del empleado.", peso=2),
        Campo("telefono", "Teléfono", "telefono", ejemplo="618 123 4567",
              ayuda="De 7 a 20 caracteres: números, + - ( ).", peso=2),
        Campo("usuario", "Usuario", "usuario", ejemplo="jperez", columna=1, peso=2,
              ayuda="3 a 30: letras, números, . _ -"),
        Campo("rol", "Rol", "catalogo", ejemplo="Empleado", columna=1, opciones=list(ROLES),
              ayuda="Define a qué módulos tiene acceso.", peso=2),
        Campo("password", "Contraseña", "password", columna=1, en_tabla=False,
              ejemplo="••••", ayuda="De 4 a 64 caracteres. Vacía = no cambiarla."),
        Campo("estatus", "Estatus", "estatus", en_formulario=False, peso=1),
    )

    def validar_extra(self, valores, errores, id_=None):
        if "usuario" not in errores and EmpleadoModel.usuario_existe(valores["usuario"], id_):
            errores["usuario"] = "Ese usuario ya está en uso."
        if "password" not in errores and not valores["password"]:
            actual = EmpleadoModel.obtener(id_) if id_ is not None else None
            if not (actual and actual["password_hash"]):      # alta, o empleado sin contraseña aún
                errores["password"] = "Campo obligatorio."
        if ("rol" not in errores and id_ is not None and id_ == sesion.id_empleado()
                and valores["rol"] != sesion.ADMINISTRADOR):
            errores["rol"] = "No puedes quitarte el rol de Administrador."

    def completar(self, valores, id_=None):
        """La contraseña se guarda como hash; si se dejó vacía al actualizar, se conserva la actual."""
        if valores["password"]:
            valores["password_hash"] = seguridad.hashear(valores["password"])
        else:
            valores["password_hash"] = EmpleadoModel.obtener(id_)["password_hash"]

    def cambiar_estatus(self, id_, activo):
        if not activo and id_ == sesion.id_empleado():
            raise ErrorPermiso("No puedes darte de baja a ti mismo.")
        super().cambiar_estatus(id_, activo)
