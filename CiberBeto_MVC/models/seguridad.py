"""Contraseñas: nunca se guardan en texto plano, solo su hash (PBKDF2-HMAC-SHA256 con sal).

Formato guardado en empleados.password_hash:  pbkdf2_sha256$iteraciones$sal$hash  (hexadecimal)
Solo usa la biblioteca estándar de Python.
"""
import hashlib
import hmac
import os

ITERACIONES = 200_000


def hashear(password):
    sal = os.urandom(16)
    resumen = hashlib.pbkdf2_hmac("sha256", password.encode(), sal, ITERACIONES)
    return f"pbkdf2_sha256${ITERACIONES}${sal.hex()}${resumen.hex()}"


def verificar(password, guardado):
    """True si `password` corresponde al hash `guardado`."""
    try:
        algoritmo, iteraciones, sal, esperado = (guardado or "").split("$")
        if algoritmo != "pbkdf2_sha256":
            return False
        resumen = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(sal), int(iteraciones))
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(resumen.hex(), esperado)
