import customtkinter as ctk

from models.base_model import ErrorBD
from views import avisos
from views import estilos as e
from views.componentes import boton, entrada, etiqueta


class PantallaLogin(ctk.CTkFrame):
    ANCHO, ALTO = 480, 540
    titulo = "Ciber Beto - Inicio de Sesión"

    def __init__(self, master, controller, al_entrar):
        """controller: AuthController. al_entrar: se llama si el login es correcto."""
        super().__init__(master, width=self.ANCHO, height=self.ALTO,
                         fg_color=e.FONDO, corner_radius=0)
        self.controller = controller
        self.al_entrar = al_entrar

        tarjeta = ctk.CTkFrame(self, width=400, height=450, corner_radius=34,
                               fg_color=e.TARJETA, border_width=0)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(tarjeta, text="CB", font=e.fuente_titulo(30),
                     text_color=e.PRIMARIO_HOVER).place(relx=0.5, y=38, anchor="n")
        ctk.CTkLabel(tarjeta, text="Ciber Beto", font=e.fuente_titulo(32),
                     text_color=e.TEXTO).place(relx=0.5, y=92, anchor="n")
        ctk.CTkLabel(tarjeta, text="Inicia sesión para continuar", font=e.fuente_texto(13),
                     text_color=e.TEXTO_SUAVE).place(relx=0.5, y=142, anchor="n")

        etiqueta(tarjeta, "Usuario", 13, "bold", ancho=340).place(x=30, y=186)
        self.entry_usuario = entrada(tarjeta, 340, 46, "Escribe el nombre de usuario", corner_radius=14)
        self.entry_usuario.place(x=30, y=212)

        etiqueta(tarjeta, "Contraseña", 13, "bold", ancho=340).place(x=30, y=272)
        self.entry_password = entrada(tarjeta, 340, 46, "Escribe tu contraseña",
                                      corner_radius=14, show="*")
        self.entry_password.place(x=30, y=298)

        boton(tarjeta, "Entrar", self._ingresar, ancho=340, alto=48, tam=16
              ).place(x=30, y=366)

        for campo in (self.entry_usuario, self.entry_password):
            campo.bind("<Return>", lambda _ev: self._ingresar())

    def _ingresar(self):
        usuario = self.entry_usuario.get()
        password = self.entry_password.get()
        try:
            entro = self.controller.verificar(usuario, password)
        except ErrorBD as err:
            avisos.error(self, "No se pudo iniciar sesión", str(err))
            return
        if entro:
            self.al_entrar()
        else:
            avisos.error_login(self, al_reintentar=self._reintentar)

    def _reintentar(self):
        self.entry_password.delete(0, "end")
        self.entry_password.focus_set()
