import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation


class ErrorValidacion(Exception):
    """Los datos capturados no son válidos.

    `errores` es un dict {clave_del_campo: mensaje} cuando se valida un formulario.
    """
    def __init__(self, mensaje, errores=None):
        super().__init__(mensaje)
        self.errores = errores or {}


def texto_requerido(valor, max_len=None):
    valor = (valor or "").strip()
    if not valor:
        raise ErrorValidacion("Campo obligatorio.")
    if max_len and len(valor) > max_len:
        raise ErrorValidacion(f"Máximo {max_len} caracteres.")
    return valor


def entero(valor, minimo=0):
    try:
        numero = int(str(valor).strip())
    except ValueError:
        numero = None
    if numero is None or numero < minimo:
        if minimo == 1:
            raise ErrorValidacion("Solo enteros mayores que 0.")
        if minimo == 0:
            raise ErrorValidacion("Solo enteros de 0 en adelante.")
        raise ErrorValidacion(f"Solo enteros desde {minimo}.")
    return numero


def decimal_positivo(valor, decimales=2):
    """Número mayor que 0 con máximo `decimales` decimales (acepta coma o punto)."""
    texto = str(valor or "").strip().replace(",", ".")
    try:
        numero = Decimal(texto)
    except InvalidOperation:
        numero = None
    if (numero is None or not numero.is_finite() or numero <= 0
            or -numero.as_tuple().exponent > decimales):
        raise ErrorValidacion(f"Mayor que 0; máximo {decimales} decimales.")
    return numero


def telefono(valor):
    valor = texto_requerido(valor, max_len=20)
    if not re.fullmatch(r"[0-9+\-\s()]{7,20}", valor):
        raise ErrorValidacion("De 7 a 20 caracteres: números, espacios, + - ( ).")
    return valor


def correo(valor, max_len=100):
    valor = texto_requerido(valor, max_len)
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]{2,}", valor):
        raise ErrorValidacion("Usa el formato nombre@dominio.com.")
    return valor


def fecha_pasada_o_hoy(valor):
    try:
        fecha = datetime.strptime((valor or "").strip(), "%d/%m/%Y").date()
    except ValueError:
        raise ErrorValidacion("Usa el formato DD/MM/AAAA.") from None
    if fecha > date.today():
        raise ErrorValidacion("La fecha no puede ser posterior a hoy.")
    return fecha


def de_catalogo(valor, opciones):
    valor = (valor or "").strip()
    if valor not in opciones:
        raise ErrorValidacion("Selecciona una opción del catálogo.")
    return valor


USUARIO_RE = r"[A-Za-z0-9._-]{3,30}"
PASSWORD_MIN, PASSWORD_MAX = 4, 64


def usuario(valor):
    valor = texto_requerido(valor, max_len=30)
    if not re.fullmatch(USUARIO_RE, valor):
        raise ErrorValidacion("De 3 a 30 caracteres: letras, números, . _ -")
    return valor


def password_opcional(valor):
    """Devuelve "" si se dejó vacía (el controlador decide si eso es válido); si no, la valida."""
    valor = valor or ""
    if valor == "":
        return ""
    if not PASSWORD_MIN <= len(valor) <= PASSWORD_MAX:
        raise ErrorValidacion(f"De {PASSWORD_MIN} a {PASSWORD_MAX} caracteres.")
    return valor
