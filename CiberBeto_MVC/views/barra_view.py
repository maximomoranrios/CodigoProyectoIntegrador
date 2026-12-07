import customtkinter as ctk

from controllers import sesion
from controllers.empleado_controller import EmpleadoController
from controllers.producto_controller import ProductoController
from controllers.proveedor_controller import ProveedorController
from views import estilos as e
from views.recursos import icono


class BarraLateral(ctk.CTkFrame):
    ANCHO, ALTO = 190, 640
    SECCIONES = [
        ("Productos", ProductoController, "icono_caja.png"),
        ("Proveedores", ProveedorController, "icono_camion.png"),
        ("Empleados", EmpleadoController, "icono_persona.png"),
    ]

    def __init__(self, app):
        super().__init__(app, width=self.ANCHO, height=self.ALTO,
                         fg_color=e.BARRA, corner_radius=0)
        logo = ctk.CTkFrame(self, width=40, height=40, corner_radius=12, fg_color=e.PRIMARIO)
        logo.place(x=18, y=24)
        ctk.CTkLabel(logo, text="CB", font=e.fuente_titulo(15),
                     text_color=e.BLANCO).place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(self, text="Ciber Beto", font=e.fuente_titulo(17),
                     text_color=e.BLANCO).place(x=68, y=22)
        ctk.CTkLabel(self, text="Inventario", font=e.fuente_texto(12),
                     text_color=e.TEXTO_BARRA).place(x=68, y=46)
        ctk.CTkFrame(self, width=154, height=1, corner_radius=0,
                     fg_color=e.BARRA_LINEA).place(x=18, y=86)

        self.botones = {}
        visibles = [s for s in self.SECCIONES if sesion.puede_ver(s[1].TITULO)]   # según el rol
        for i, (texto, controller, archivo) in enumerate(visibles):
            boton = ctk.CTkButton(
                self, text=f"  {texto}", image=icono(archivo, 20, color=e.BLANCO),
                compound="left", anchor="w", width=154, height=44, corner_radius=12,
                fg_color="transparent", hover_color=e.BARRA_HOVER, text_color=e.TEXTO_BARRA,
                font=e.fuente_texto(15, "bold"), command=lambda c=controller: app.ir_modulo(c))
            boton.place(x=18, y=106 + i * 54)
            self.botones[controller] = boton

        nombre = sesion.nombre()
        ctk.CTkLabel(self, text=nombre if len(nombre) <= 20 else nombre[:19] + "…",
                     font=e.fuente_texto(13, "bold"), text_color=e.BLANCO, anchor="w",
                     width=154).place(x=18, rely=1.0, y=-128)
        ctk.CTkLabel(self, text=sesion.rol(), font=e.fuente_texto(12),
                     text_color=e.TEXTO_BARRA, anchor="w", width=154).place(x=18, rely=1.0, y=-106)
        ctk.CTkFrame(self, width=154, height=1, corner_radius=0,
                     fg_color=e.BARRA_LINEA).place(x=18, rely=1.0, y=-76)
        ctk.CTkButton(
            self, text="  Cerrar sesión", image=icono("icono_salir.png", 20, color=e.BLANCO),
            compound="left", anchor="w", width=154, height=44, corner_radius=12,
            fg_color="transparent", hover_color=e.BARRA_HOVER, text_color=e.TEXTO_BARRA,
            font=e.fuente_texto(15, "bold"), command=app.cerrar_sesion
        ).place(x=18, rely=1.0, y=-62)

    def marcar(self, controller_cls):
        for controller, boton in self.botones.items():
            activo = controller is controller_cls
            boton.configure(fg_color=e.PRIMARIO if activo else "transparent",
                            hover_color=e.PRIMARIO if activo else e.BARRA_HOVER,
                            text_color=e.BLANCO if activo else e.TEXTO_BARRA)
