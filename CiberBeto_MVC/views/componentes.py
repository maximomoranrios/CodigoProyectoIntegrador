import customtkinter as ctk

from views import estilos as e

_ESTILOS_BOTON = {
    "primario": (e.PRIMARIO, e.PRIMARIO_HOVER, e.BLANCO, 0, e.PRIMARIO),
    "secundario": (e.TARJETA, e.HOVER_SUAVE, e.TEXTO, 2, e.BORDE_FUERTE),
    "peligro": (e.ROJO, e.ROJO_HOVER, e.BLANCO, 0, e.ROJO),
}


def boton(master, texto, comando, ancho=170, alto=44, tam=16, estilo="primario"):
    """estilo: "primario" (azul), "secundario" (blanco con borde) o "peligro" (rojo)."""
    relleno, hover, color_texto, borde, color_borde = _ESTILOS_BOTON[estilo]
    return ctk.CTkButton(
        master, text=texto, command=comando, width=ancho, height=alto,
        corner_radius=14, border_width=borde, border_color=color_borde,
        fg_color=relleno, hover_color=hover, text_color=color_texto,
        font=e.fuente_texto(tam, "bold"))


def aplicar_estilo(boton_ctk, estilo):
    relleno, hover, color_texto, borde, color_borde = _ESTILOS_BOTON[estilo]
    boton_ctk.configure(fg_color=relleno, hover_color=hover, text_color=color_texto,
                        border_width=borde, border_color=color_borde)


def boton_ayuda(master, comando):
    normal, resaltado = "#e3ecf8", "#d2e1f4"
    marco = ctk.CTkFrame(master, width=36, height=36, corner_radius=18,
                         border_width=0, fg_color=normal, cursor="hand2")
    texto = ctk.CTkLabel(marco, text="?", font=e.fuente_texto(18, "bold"),
                         text_color=e.PRIMARIO_HOVER, cursor="hand2")
    texto.place(relx=0.5, rely=0.5, anchor="center")

    def pintar(color):
        marco.configure(fg_color=color)
        texto.configure(fg_color=color)

    for pieza in (marco, texto):
        pieza.bind("<Button-1>", lambda _ev: comando())
        pieza.bind("<Enter>", lambda _ev: pintar(resaltado))
        pieza.bind("<Leave>", lambda _ev: pintar(normal))
    return marco


def entrada(master, ancho, alto=36, ejemplo="", **extra):
    opciones = dict(
        width=ancho, height=alto, corner_radius=min(14, alto // 2), border_width=2,
        border_color=e.BORDE, fg_color=e.CAMPO, text_color=e.TEXTO,
        placeholder_text=ejemplo, placeholder_text_color=e.PLACEHOLDER,
        font=e.fuente_texto(14))
    opciones.update(extra)
    return ctk.CTkEntry(master, **opciones)


def etiqueta(master, texto, tam=14, peso="normal", color=e.TEXTO, ancho=260, **extra):
    return ctk.CTkLabel(master, text=texto, font=e.fuente_texto(tam, peso),
                        text_color=color, anchor="w", width=ancho, **extra)
