import tkinter as tk

import customtkinter as ctk

from controllers import sesion
from controllers.auth_controller import AuthController
from controllers.producto_controller import ProductoController
from models.esquema import actualizar_esquema
from views.barra_view import BarraLateral
from views.crud_view import PantallaCrud
from views.form_view import PantallaFormulario
from views.login_view import PantallaLogin
from views.recursos import escala


class App(ctk.CTk):

    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        self.resizable(True, True)
        # La pantalla (columna 1) ocupa todo el espacio; la barra lateral (columna 0) mantiene su ancho.
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self._pantalla = None
        self._barra = None
        self._modo_barra = None
        self.ir_login()

    def mostrar(self, clase, *args):
        pantalla = clase(self, *args)
        if self._pantalla is not None:
            self._pantalla.destroy()
        con_barra = getattr(pantalla, "CON_BARRA", False)
        if con_barra and self._barra is None:
            self._barra = BarraLateral(self)
            self._barra.grid(row=0, column=0, sticky="ns")
        elif not con_barra and self._barra is not None:
            self._barra.destroy()
            self._barra = None
        if con_barra:
            self._barra.marcar(type(pantalla.controller))

        x_pantalla = BarraLateral.ANCHO if con_barra else 0
        ancho = pantalla.ANCHO + x_pantalla
        self.title(pantalla.titulo)
        self.minsize(ancho, pantalla.ALTO)          # el tamaño de diseño es el mínimo
        if con_barra != self._modo_barra:
            # Solo al pasar de login a módulos (o al revés) se reajusta el tamaño y se centra;
            # entre pantallas del mismo tipo se respeta el tamaño que el usuario eligió.
            self._modo_barra = con_barra
            try:
                self.state("normal")
            except tk.TclError:
                pass
            k = escala(self)
            x = max((self.winfo_screenwidth() - int(ancho * k)) // 2, 0)
            y = max((self.winfo_screenheight() - int(pantalla.ALTO * k)) // 2 - 20, 0)
            self.geometry(f"{ancho}x{pantalla.ALTO}+{x}+{y}")
        self.configure(fg_color=pantalla.cget("fg_color"))
        pantalla.grid(row=0, column=1, sticky="nsew")
        self._pantalla = pantalla

    def ir_login(self):
        sesion.cerrar()
        self.mostrar(PantallaLogin, AuthController(),
                     lambda: self.after(10, lambda: self.ir_modulo(ProductoController, forzar=True)))

    def cerrar_sesion(self):
        """Vuelve al inicio de sesión; si el formulario tiene cambios sin guardar, pregunta antes."""
        confirmar = getattr(self._pantalla, "confirmar_salida", None)
        if confirmar is None:
            self.ir_login()
        else:
            confirmar(self.ir_login)

    def ir_modulo(self, controller_cls, forzar=False):
        """Abre la lista de un módulo; si el formulario tiene cambios sin guardar, pregunta antes."""
        if not sesion.puede_ver(controller_cls.TITULO):      # el rol no tiene acceso a ese módulo
            return
        destino = lambda: self.mostrar(PantallaCrud, controller_cls)
        confirmar = getattr(self._pantalla, "confirmar_salida", None)
        if forzar or confirmar is None:
            destino()
        else:
            confirmar(destino)

    def ir_formulario(self, controller, id_=None, valores=None):
        self.mostrar(PantallaFormulario, controller, id_, valores)


if __name__ == "__main__":
    error_bd = actualizar_esquema()
    if error_bd:
        print(f"Aviso: no se pudo actualizar la base de datos: {error_bd}")
    App().mainloop()
