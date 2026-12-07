from datetime import date
from decimal import Decimal, InvalidOperation

import customtkinter as ctk

from controllers.validaciones import ErrorValidacion
from models.base_model import ErrorBD
from views import avisos
from views import estilos as e
from views.componentes import boton, boton_ayuda, entrada, etiqueta
from views.recursos import icono


class PantallaFormulario(ctk.CTkFrame):
    ANCHO, ALTO = 960, 640
    ANCHO_PANEL = 279
    CON_BARRA = True
    X_COLUMNAS = (28, 297)
    Y_INICIO = 66
    PASO = 80
    ANCHO_CAMPO, ALTO_CAMPO = 200, 34

    def __init__(self, app, controller, id_=None, valores=None):
        """
        id_         None para registrar, o el id del elemento a actualizar
        valores     {clave: texto} para llenar el formulario al actualizar
        """
        super().__init__(app, width=self.ANCHO, height=self.ALTO,
                         fg_color=e.TARJETA, corner_radius=0)
        self.app = app
        self.controller = controller
        self.id = id_
        self.accion = "Registrar" if id_ is None else "Actualizar"
        self.titulo = f"Ciber Beto - {self.accion} {controller.TITULO}"
        self.widgets, self.ayudas = {}, {}

        self._construir_panel_derecho()
        # Los campos viven en un lienzo de tamaño fijo, centrado en el área blanca; el panel
        # azul se queda a la derecha y ambos se acomodan al redimensionar la ventana.
        self.lienzo = ctk.CTkFrame(self, width=self.ANCHO - self.ANCHO_PANEL, height=self.ALTO,
                                   fg_color=e.TARJETA, corner_radius=0)
        self.lienzo.place(relx=0.5, x=-self.ANCHO_PANEL // 2, rely=0.5, anchor="center")
        # Al registrar, el controlador puede sugerir valores (ej. el empleado que inició sesión).
        self._construir_campos(valores if valores is not None else controller.valores_iniciales())
        self._construir_pie()
        self._valores_iniciales = self._leer()

    def _construir_panel_derecho(self):
        panel = ctk.CTkFrame(self, width=self.ANCHO_PANEL, height=self.ALTO, corner_radius=0,
                             fg_color=e.PRIMARIO, border_width=0)
        panel.place(relx=1.0, y=0, relheight=1, anchor="ne")
        ctk.CTkLabel(panel, text=f"{self.accion}\n{self.controller.TITULO}",
                     font=e.fuente_titulo(30), text_color=e.BLANCO,
                     justify="center", width=239).place(relx=0.5, rely=0.5, y=-91, anchor="n")
        ctk.CTkLabel(panel, text="", image=icono("icono_papel.png", 71, color=e.BLANCO),
                     width=71, height=71).place(relx=0.5, rely=0.5, y=0, anchor="n")
        boton_ayuda(panel, lambda: avisos.ayuda_rapida(self)).place(x=128, y=16)

    def _construir_campos(self, valores):
        filas = [0, 0]
        for campo in self.controller.campos_formulario:
            col = campo.columna
            x = self.X_COLUMNAS[col]
            y = self.Y_INICIO + filas[col] * self.PASO
            filas[col] += 1

            # La contraseña al actualizar es opcional (vacía = conservar la actual).
            opcional = campo.tipo == "password" and self.id is not None
            etiqueta(self.lienzo, campo.etiqueta + ("" if opcional else " *"), 14, "bold").place(x=x, y=y - 24)
            widget = self._crear_widget(campo, x, y, valores.get(campo.clave, ""))
            self.widgets[campo.clave] = widget
            ayuda = etiqueta(self.lienzo, campo.ayuda, 12, color=e.TEXTO_SUAVE, height=16)
            ayuda.place(x=x, y=y + self.ALTO_CAMPO + 3)
            self.ayudas[campo.clave] = ayuda

    def _crear_widget(self, campo, x, y, valor):
        limpiar = lambda *_a, k=campo.clave: self._limpiar_error(k)

        if campo.tipo in ("catalogo", "lista"):
            opciones = self.controller.opciones(campo)
            if valor and valor not in opciones:      # dato antiguo fuera del catálogo
                opciones.append(valor)
            widget = ctk.CTkComboBox(
                self.lienzo, values=opciones, width=self.ANCHO_CAMPO, height=self.ALTO_CAMPO,
                corner_radius=14, border_width=2, border_color=e.BORDE, fg_color=e.CAMPO,
                button_color=e.PRIMARIO, button_hover_color=e.PRIMARIO_HOVER,
                text_color=e.TEXTO, dropdown_fg_color=e.TARJETA,
                dropdown_text_color=e.TEXTO, dropdown_hover_color=e.HOVER_SUAVE,
                font=e.fuente_texto(14), dropdown_font=e.fuente_texto(14),
                state="readonly", command=limpiar)
            widget.set(valor)
            widget.place(x=x, y=y)
            return widget

        extra = {"show": "*"} if campo.tipo == "password" else {}
        widget = entrada(self.lienzo, self.ANCHO_CAMPO, self.ALTO_CAMPO, campo.ejemplo, **extra)
        if valor:
            widget.insert(0, valor)
        widget.bind("<Key>", limpiar)
        widget.place(x=x, y=y)

        derecha = x + self.ANCHO_CAMPO
        if campo.tipo in ("entero", "decimal"):
            for texto, delta, dy in (("▲", 1, 3), ("▼", -1, 16)):
                ctk.CTkButton(
                    self.lienzo, text=texto, width=20, height=13, corner_radius=3,
                    border_width=0, fg_color=e.CAMPO, bg_color=e.CAMPO,
                    hover_color=e.HOVER_SUAVE,
                    text_color=e.TEXTO, font=ctk.CTkFont(size=8),
                    command=lambda c=campo, w=widget, d=delta: self._ajustar(c, w, d)
                ).place(x=derecha - 26, y=y + dy)
        elif campo.tipo == "fecha":
            ctk.CTkButton(
                self.lienzo, text="", image=icono("icono_calendario.png", 22, color=e.ICONO),
                width=28, height=28, corner_radius=3, border_width=0,
                fg_color=e.CAMPO, bg_color=e.CAMPO, hover_color=e.HOVER_SUAVE,
                command=lambda w=widget, k=campo.clave: self._poner_hoy(w, k)
            ).place(x=derecha - 33, y=y + 2)
        return widget

    def _construir_pie(self):
        etiqueta(self.lienzo, "Todos los campos son obligatorios. Revisa el formato de "
                       "ejemplo en cada campo.", 12, color=e.TEXTO_SUAVE, ancho=440,
                 wraplength=440, justify="left", height=36).place(x=28, y=534)
        boton(self.lienzo, self.accion, self._guardar).place(x=37, y=574)
        boton(self.lienzo, "Cancelar", self._cancelar, estilo="secundario").place(x=249, y=574)

    def _leer(self):
        return {clave: w.get() for clave, w in self.widgets.items()}

    def _hay_cambios(self):
        return self._leer() != self._valores_iniciales

    def _ajustar(self, campo, widget, delta):
        texto = widget.get().strip().replace(",", ".")
        try:
            actual = Decimal(texto) if campo.tipo == "decimal" else int(texto)
        except (ValueError, InvalidOperation):
            actual = None
        if campo.tipo == "decimal":
            nuevo = Decimal("1.00") if actual is None else max(Decimal("0.01"), actual + delta)
            nuevo = f"{nuevo:.2f}"
        else:
            nuevo = campo.minimo if actual is None else max(campo.minimo, actual + delta)
        widget.delete(0, "end")
        widget.insert(0, str(nuevo))
        self._limpiar_error(campo.clave)

    def _poner_hoy(self, widget, clave):
        widget.delete(0, "end")
        widget.insert(0, date.today().strftime("%d/%m/%Y"))
        self._limpiar_error(clave)

    def _limpiar_error(self, clave):
        campo = next(c for c in self.controller.campos_formulario if c.clave == clave)
        self.widgets[clave].configure(border_color=e.BORDE)
        self.ayudas[clave].configure(text=campo.ayuda, text_color=e.TEXTO_SUAVE)

    def _mostrar_errores(self, errores):
        for clave in self.widgets:
            if clave in errores:
                self.widgets[clave].configure(border_color=e.ROJO)
                self.ayudas[clave].configure(text=errores[clave], text_color=e.ROJO)
            else:
                self._limpiar_error(clave)
        primero = next((c for c in self.widgets if c in errores), None)
        if primero:
            self.widgets[primero].focus_set()

    def _guardar(self):
        datos = self._leer()
        try:
            if self.id is None:
                self.controller.registrar(datos)
            else:
                self.controller.actualizar(self.id, datos)
        except ErrorValidacion as err:
            self._mostrar_errores(err.errores)
            return
        except ErrorBD as err:
            avisos.error(self, "No se pudo guardar", str(err))
            return
        app = self.app
        self._volver()
        avisos.exito(app)

    def _cancelar(self):
        self.confirmar_salida(self._volver)

    def confirmar_salida(self, continuar):
        if self._hay_cambios():
            avisos.salir_sin_guardar(self, al_salir=continuar)
        else:
            continuar()

    def _volver(self):
        self.app.ir_modulo(type(self.controller), forzar=True)
