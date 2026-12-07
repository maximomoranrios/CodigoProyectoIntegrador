"""Conexión a la base de datos MySQL.

Los datos de conexión se pueden cambiar con variables de entorno
(sin tocar el código). Si no se definen, se usan los valores de siempre.
"""
import os

import mysql.connector
from mysql.connector import Error

CONFIG = {
    "host": os.getenv("CIBERBETO_DB_HOST", "localhost"),
    "database": os.getenv("CIBERBETO_DB_NAME", "ciber_beto"),
    "user": os.getenv("CIBERBETO_DB_USER", "root"),
    "password": os.getenv("CIBERBETO_DB_PASSWORD", ""),
}


def conectar():
    try:
        conexion = mysql.connector.connect(**CONFIG)
        if conexion.is_connected():
            return conexion
    except Error as e:
        print(f"Error al conectar a la base de datos: {e}")
    return None
