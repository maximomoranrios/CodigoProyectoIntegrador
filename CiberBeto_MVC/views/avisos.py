import tkinter as tk

import customtkinter as ctk

from views import estilos as e
from views.componentes import boton
from views.recursos import icono


class _Aviso(ctk.CTkFrame):
    def __init__(self, pantalla, titulo, mensaje, botones, icono_png=None,
                 ancho=460, alto=270, alinear_mensaje="center", tam_mensaje=15):
        """botones: lista de (texto, funcion_o_None, estilo); estilo = primario/secundario/peligro."""
        super().__init__(pantalla.winfo_toplevel(), fg_color=e.BORDE_FUERTE, corner_radius=0)
        self.place(x=0, y=0, relwidth=1, relheight=1)

        tarjeta = ctk.CTkFrame(self, width=ancho, height=alto, fg_color=e.TARJETA, corner_radius=24)
        tarjeta.pack_propagate(False)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")

        if icono_png:
            ctk.CTkLabel(tarjeta, text="", image=icono(icono_png, 44),
                         width=44, height=44).pack(pady=(31, 0))
        ctk.CTkLabel(tarjeta, text=titulo, font=e.fuente_titulo(22),
                     text_color=e.TEXTO).pack(pady=(14 if icono_png else 31, 0))
        ctk.CTkLabel(tarjeta, text=mensaje, font=e.fuente_texto(tam_mensaje),
                     text_color=e.TEXTO_SUAVE, wraplength=ancho - 70,
                     justify=alinear_mensaje).pack(pady=(10, 0), padx=35)

        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(side="bottom", pady=(0, 31))
        for texto, funcion, estilo in botones:
            ancho_boton = max(100, len(texto) * 10 + 56)
            boton(fila, texto, lambda f=funcion: self._cerrar(f),
                  ancho=ancho_boton, alto=44, tam=15, estilo=estilo).pack(side="left", padx=8)

        self.after(20, self._bloquear_fondo)

    def _bloquear_fondo(self):
        try:
            self.grab_set()
        except tk.TclError:
            pass

    def _cerrar(self, callback):
        self.destroy()
        if callback:
            callback()


def confirmar_eliminar(pantalla, singular, id_, al_confirmar):
    _Aviso(pantalla, f"¿Eliminar este {singular}?",
           f"Se eliminará de forma permanente el {singular} con ID {id_}. "
           "Esta acción no se puede deshacer.",
           [("Cancelar", None, "secundario"), ("Eliminar", al_confirmar, "peligro")], "icono_warn.png")


def confirmar_estatus(pantalla, singular, id_, activar, al_confirmar):
    if activar:
        _Aviso(pantalla, f"¿Reactivar este {singular}?",
               f"El {singular} con ID {id_} volverá a estar Activo.",
               [("Cancelar", None, "secundario"), ("Reactivar", al_confirmar, "primario")], "icono_warn.png")
    else:
        _Aviso(pantalla, f"¿Dar de baja este {singular}?",
               f"El {singular} con ID {id_} pasará a Inactivo. "
               "Podrás reactivarlo desde la lista de inactivos.",
               [("Cancelar", None, "secundario"), ("Dar de baja", al_confirmar, "peligro")], "icono_warn.png")


def exito(pantalla, mensaje="La información se guardó correctamente.", duracion_ms=2600):
    ventana = pantalla.winfo_toplevel()
    nota = ctk.CTkFrame(ventana, fg_color=e.TARJETA, corner_radius=14,
                        border_width=2, border_color=e.VERDE)
    ctk.CTkLabel(nota, text="", image=icono("icono_ok.png", 24), width=24,
                 height=24).pack(side="left", padx=(14, 8), pady=12)
    ctk.CTkLabel(nota, text=mensaje, font=e.fuente_texto(13, "bold"),
                 text_color=e.TEXTO).pack(side="left", padx=(0, 18))
    nota.place(relx=1.0, rely=1.0, x=-24, y=-24, anchor="se")
    ventana.after(duracion_ms, lambda: nota.winfo_exists() and nota.destroy())


def error(pantalla, titulo, mensaje, texto_boton="Aceptar", al_cerrar=None):
    _Aviso(pantalla, titulo, mensaje, [(texto_boton, al_cerrar, "primario")], "icono_error.png")


def error_login(pantalla, al_reintentar=None):
    error(pantalla, "Inicio de sesión no exitoso",
          "Usuario o contraseña incorrectos. Verifica tus datos e inténtalo de nuevo.",
          "Reintentar", al_reintentar)


def salir_sin_guardar(pantalla, al_salir):
    _Aviso(pantalla, "¿Salir sin guardar?",
           "Los datos capturados no se guardarán. ¿Deseas salir de esta pantalla?",
           [("Seguir editando", None, "secundario"), ("Salir", al_salir, "primario")], "icono_warn.png")


TEXTO_AYUDA_RAPIDA = (
    "• Fecha: dd/mm/aaaa (ej. 12/11/2026).\n"
    "• Precio: número con dos decimales (ej. 250.00).\n"
    "• Teléfono: de 7 a 20 caracteres (números, espacios, + - ( )).\n"
    "• Correo: formato nombre@dominio.com (sin espacios).\n"
    "• Para buscar: escribe el nombre; los resultados aparecen mientras escribes.\n"
    "• Proveedor: elige quién surte el producto.\n"
    "• Empleado: se asigna solo; el Administrador puede elegirlo.\n"
    "• Empleados (solo Administrador): usuario, contraseña y rol.\n"
    "• Estatus: la papelera da de baja y la flecha reactiva.\n"
    "• Cancelar te regresa a la lista; cambia de sección en la barra lateral."
)


def ayuda_rapida(pantalla):
    lineas = TEXTO_AYUDA_RAPIDA.count("\n") + 1
    alto = max(340, 215 + 19 * lineas)
    _Aviso(pantalla, "Ayuda rápida", TEXTO_AYUDA_RAPIDA, [("Cerrar", None, "primario")],
           ancho=560, alto=alto, alinear_mensaje="left", tam_mensaje=14)
