from functools import lru_cache
import tkinter.font as tkfont

import customtkinter as ctk

FONDO = "#eef2fa"
TARJETA = "#ffffff"
BLANCO = "#ffffff"
BORDE = "#dfe5f1"
BORDE_FUERTE = "#c7d2e8"
CAMPO = "#f7f9fd"
PRIMARIO = "#3b7dbf"
PRIMARIO_HOVER = "#2f6aa3"
HOVER_SUAVE = "#e6eef9"
TEXTO = "#1f2d3d"
TEXTO_SUAVE = "#6b7a96"
PLACEHOLDER = "#9aa6bd"
ICONO = "#4a5a78"
FILA_HOVER = "#f2f6fc"
ROJO = "#d64545"
ROJO_HOVER = "#b83a3a"
VERDE = "#2e9e6b"
BARRA = "#1c3150"
BARRA_HOVER = "#27426a"
BARRA_LINEA = "#2c4770"
TEXTO_BARRA = "#c5d3ea"

FUENTES = ("Segoe UI", "Helvetica", "Arial")


@lru_cache(maxsize=None)
def _familia(preferidas):
    disponibles = {f.lower() for f in tkfont.families()}
    for nombre in preferidas:
        if nombre.lower() in disponibles:
            return nombre
    return preferidas[-1]


def familia_texto():
    return _familia(FUENTES)


def fuente_titulo(tam, peso="bold"):
    return ctk.CTkFont(family=_familia(FUENTES), size=tam, weight=peso)


def fuente_texto(tam, peso="normal"):
    return ctk.CTkFont(family=_familia(FUENTES), size=tam, weight=peso)
