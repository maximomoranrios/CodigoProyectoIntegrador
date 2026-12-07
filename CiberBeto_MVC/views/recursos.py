from functools import lru_cache
from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageChops, ImageOps

RUTA_ASSETS = Path(__file__).resolve().parent.parent / "assets"


@lru_cache(maxsize=None)
def icono(nombre, ancho, alto=None, color=None):
    """Carga un PNG de assets/. Con `color` (ej. "#ffffff") repinta los trazos oscuros
    de ese color y vuelve transparente el relleno blanco; útil sobre fondos de color."""
    imagen = Image.open(RUTA_ASSETS / nombre).convert("RGBA")
    if color:
        # Los trazos oscuros pasan a `color`; el relleno blanco queda transparente.
        oscuridad = ImageOps.invert(imagen.convert("L"))
        alfa = ImageChops.multiply(imagen.getchannel("A"), oscuridad)
        relleno = Image.new("RGBA", imagen.size, color)
        relleno.putalpha(alfa)
        imagen = relleno
    return ctk.CTkImage(light_image=imagen, size=(ancho, alto or ancho))


def escala(ventana):
    """Factor de escala de pantalla de `ventana` (1.25 si Windows está al 125 %).

    CustomTkinter escala solo sus propios widgets. Los de tkinter «puro»
    (tk.Frame, tk.Label...) y las coordenadas en píxeles reales de la ventana
    (winfo_width, winfo_rootx...) hay que multiplicarlos por este factor."""
    try:
        return float(ctk.ScalingTracker.get_widget_scaling(ventana))
    except Exception:
        return 1.0
