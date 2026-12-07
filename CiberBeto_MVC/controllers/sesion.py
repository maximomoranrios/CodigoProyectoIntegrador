"""Quién inició sesión y qué puede hacer.

PERMISOS es la única tabla de privilegios: para cada rol, los módulos que puede abrir
(por el TITULO del controlador) y las acciones permitidas en cada uno.
  agregar  -> botón Agregar         editar -> lápiz
  baja     -> papelera / reactivar (dar de baja o eliminar)
Un módulo que no aparece para un rol no se muestra en la barra lateral ni se puede abrir.
"""
from models.base_model import ErrorBD

ADMINISTRADOR, EMPLEADO = "Administrador", "Empleado"
ROLES = (ADMINISTRADOR, EMPLEADO)

_TODO = {"agregar", "editar", "baja"}
PERMISOS = {
    ADMINISTRADOR: {"Productos": _TODO, "Proveedores": _TODO, "Empleados": _TODO},
    EMPLEADO: {"Productos": {"agregar", "editar"}, "Proveedores": {"agregar", "editar"}},
}


class ErrorPermiso(ErrorBD):
    """El rol de la sesión actual no permite la acción (las pantallas lo muestran como aviso)."""


_actual = None     # {"id": ..., "nombre": ..., "rol": ...} mientras haya sesión


def iniciar(id_empleado, nombre, rol):
    global _actual
    _actual = {"id": id_empleado, "nombre": nombre, "rol": rol}


def cerrar():
    global _actual
    _actual = None


def id_empleado():
    return _actual["id"] if _actual else None


def nombre():
    return _actual["nombre"] if _actual else ""


def rol():
    return _actual["rol"] if _actual else ""


def es_admin():
    return rol() == ADMINISTRADOR


def puede_ver(modulo):
    return modulo in PERMISOS.get(rol(), {})


def puede(modulo, accion):
    return accion in PERMISOS.get(rol(), {}).get(modulo, ())
