from controllers import sesion
from models import seguridad
from models.empleado_model import EmpleadoModel


class AuthController:
    """Inicio de sesión contra la tabla empleados (usuario + contraseña con hash).

    Solo entran empleados Activos; al entrar queda guardada la sesión (quién es y su rol)."""

    def verificar(self, usuario, password):
        usuario = (usuario or "").strip()
        if not usuario or not password:
            return False
        fila = EmpleadoModel.por_usuario(usuario)
        if (fila is None or fila["estatus"] != "V"
                or not seguridad.verificar(password, fila["password_hash"])):
            return False
        sesion.iniciar(fila["idEmpleado"], fila["nombre"], fila["rol"])
        return True
