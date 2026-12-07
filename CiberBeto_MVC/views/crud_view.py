import tkinter as tk
from decimal import Decimal, InvalidOperation

import customtkinter as ctk

from models.base_model import ErrorBD
from views import avisos
from views import estilos as e
from views.componentes import aplicar_estilo, boton, boton_ayuda, entrada, etiqueta
from views.recursos import escala, icono


class PantallaCrud(ctk.CTkFrame):
    ANCHO, ALTO = 960, 640
    CON_BARRA = True
    MARGEN = 28
    Y_TABLA = 150
    ANCHO_TABLA = 840          # ancho de diseño (mínimo); self.ancho_tabla crece con la ventana
    ANCHO_ICONOS = 62
    ALTO_ENCABEZADO, ALTO_FILA = 44, 52
    ALTO_CUERPO = 396
    MAX_FILAS = 200

    def __init__(self, app, controller_cls):
        super().__init__(app, width=self.ANCHO, height=self.ALTO,
                         fg_color=e.FONDO, corner_radius=0)
        self.app = app
        self.controller = controller_cls()
        self.titulo = f"Ciber Beto - {self.controller.TITULO}"
        self._filtro_aplicado = ""
        self._busqueda_pendiente = None
        self._fila_activa = None
        self.estatus = "V"
        self.ancho_tabla = self.ANCHO_TABLA
        self._alto_cuerpo = self.ALTO_CUERPO
        self._filas = []
        self._tam_pendiente = None
        self._redimension_pendiente = None
        self._boton_agregar = None

        self._k = escala(self)
        # Las tablas con muchas columnas (Productos) usan letra de 11 px para que quepan sin cortar palabras.
        self._tam_tabla = 11 if len(self.controller.campos_tabla) > 10 else 12
        self._anchos = self._calcular_anchos()
        self._construir()
        self._cargar()
        self.bind("<Configure>", self._al_redimensionar, add="+")

    def _calcular_anchos(self):
        pesos = [c.peso for c in self.controller.campos_tabla]
        anchos = [max(50, self.ancho_tabla * p // sum(pesos)) for p in pesos]
        anchos[-1] += self.ancho_tabla - sum(anchos)
        return anchos

    def _px(self, valor):
        """Convierte píxeles de diseño a píxeles reales de pantalla.

        CustomTkinter escala sus propios widgets, pero los tk.Frame / tk.Label de la
        tabla no: sin esta conversión, con Windows al 125 % la tabla quedaba más
        angosta que el buscador, desfasada de sus filas y con los íconos recortados."""
        return int(round(valor * self._k))

    def _bordes_columnas(self):
        acumulado, bordes = 0, [0]
        for ancho in self._anchos:
            acumulado += ancho
            bordes.append(self._px(acumulado))
        return bordes

    def _set_scaling(self, *args, **kwargs):
        """Si la ventana cambia de monitor (otra escala), se redibuja la tabla."""
        super()._set_scaling(*args, **kwargs)
        if args and hasattr(self, "cuerpo"):
            self._k = float(args[0])
            self.after(50, self._redibujar_tabla)

    def _redibujar_tabla(self):
        """Redibuja encabezado y filas con los datos ya consultados (sin volver a la BD)."""
        if self.winfo_exists():
            self._marco_encabezado.destroy()
            self._dibujar_encabezado()
            self._mostrar_filas()

    def _al_redimensionar(self, evento):
        """La ventana cambió de tamaño: espera a que termine el arrastre y acomoda la pantalla."""
        self._tam_pendiente = (evento.width / self._k, evento.height / self._k)
        if self._redimension_pendiente is not None:
            self.after_cancel(self._redimension_pendiente)
        self._redimension_pendiente = self.after(80, self._aplicar_tamano)

    def _aplicar_tamano(self):
        self._redimension_pendiente = None
        if not self.winfo_exists() or self._tam_pendiente is None:
            return
        ancho, alto = self._tam_pendiente
        ancho_tabla = max(self.ANCHO_TABLA,
                          int(ancho) - 2 * self.MARGEN - self.ANCHO_ICONOS - 2)
        alto_cuerpo = max(self.ALTO_CUERPO,
                          int(alto) - self.Y_TABLA - self.ALTO_ENCABEZADO - 50)
        cambio_ancho = ancho_tabla != self.ancho_tabla
        if not cambio_ancho and alto_cuerpo == self._alto_cuerpo:
            return
        self.ancho_tabla, self._alto_cuerpo = ancho_tabla, alto_cuerpo
        self._anchos = self._calcular_anchos()
        self._acomodar_controles()
        self.cuerpo.configure(width=self.ancho_tabla + self.ANCHO_ICONOS + 8,
                              height=self._alto_cuerpo)
        if cambio_ancho:
            self._redibujar_tabla()

    def _acomodar_controles(self):
        """Reparte el ancho extra entre el buscador y los botones de la fila superior."""
        extra = self.ancho_tabla - self.ANCHO_TABLA
        con_estatus = self.controller.tiene_estatus
        self.buscador.configure(width=(370 if con_estatus else 560) + extra)
        if con_estatus:
            for clave, x in (("V", self.MARGEN + 384), ("B", self.MARGEN + 492)):
                self._botones_estatus[clave].place(x=x + extra, y=96)
        if self._boton_agregar is not None:
            self._boton_agregar.place(x=self.MARGEN + self.ancho_tabla - 162, y=96)

    def _construir(self):
        cabecera = ctk.CTkFrame(self, width=self.ANCHO, height=80, corner_radius=0,
                                fg_color=e.TARJETA, border_width=0)
        cabecera.place(x=0, y=0, relwidth=1)
        ctk.CTkLabel(cabecera, text=self.controller.TITULO, font=e.fuente_titulo(28),
                     text_color=e.TEXTO).place(x=self.MARGEN, rely=0.5, anchor="w")
        boton_ayuda(cabecera, lambda: avisos.ayuda_rapida(self)
                    ).place(relx=1.0, x=-self.MARGEN, y=22, anchor="ne")
        ctk.CTkFrame(self, width=self.ANCHO, height=1, corner_radius=0,
                     fg_color=e.BORDE).place(x=0, y=80, relwidth=1)

        con_estatus = self.controller.tiene_estatus
        self.buscador = entrada(self, 370 if con_estatus else 560, 38,
                                "Buscar por nombre...")
        self.buscador.place(x=self.MARGEN, y=96)
        self.buscador.bind("<Return>", lambda _ev: self._cargar())
        self.buscador.bind("<KeyRelease>", self._al_teclear)
        if con_estatus:
            self._botones_estatus = {}
            for clave, texto, x, ancho in (("V", "Activos", self.MARGEN + 384, 100),
                                           ("B", "Inactivos", self.MARGEN + 492, 108)):
                self._botones_estatus[clave] = boton(
                    self, texto, lambda c=clave: self._filtrar_estatus(c), ancho=ancho, alto=38, tam=14)
                self._botones_estatus[clave].place(x=x, y=96)
            self._pintar_filtro()
        if self.controller.puede("agregar"):
            self._boton_agregar = boton(self, "Agregar", self._agregar, ancho=162, alto=38)
            self._boton_agregar.place(x=self.MARGEN + self.ancho_tabla - 162, y=96)

        self._dibujar_encabezado()
        self.cuerpo = ctk.CTkScrollableFrame(
            self, width=self.ancho_tabla + self.ANCHO_ICONOS + 8, height=self._alto_cuerpo,
            fg_color="transparent", corner_radius=0, border_width=0,
            scrollbar_button_color=e.BORDE_FUERTE, scrollbar_button_hover_color=e.PRIMARIO)
        self.cuerpo.place(x=self.MARGEN, y=self.Y_TABLA + self.ALTO_ENCABEZADO)

        self.contador = etiqueta(self, "", 12, color=e.TEXTO_SUAVE, ancho=400)
        self.contador.place(x=self.MARGEN, rely=1.0, y=-36)

    def _pintar_filtro(self):
        for clave, boton_filtro in self._botones_estatus.items():
            aplicar_estilo(boton_filtro, "primario" if clave == self.estatus else "secundario")

    def _filtrar_estatus(self, clave):
        if clave != self.estatus:
            self.estatus = clave
            self._pintar_filtro()
            self._cargar()

    def _celda(self, master, campo, texto, x0, x1, encabezado=False):
        derecha = campo.tipo in ("entero", "decimal")
        color = e.TEXTO_SUAVE if encabezado else e.TEXTO
        if campo.tipo == "estatus" and not encabezado:
            color = e.VERDE if texto == "Activo" else e.ROJO
        return tk.Label(
            master, text=texto, anchor="e" if derecha else "w",
            justify="right" if derecha else "left", padx=self._px(4),
            wraplength=x1 - x0 - self._px(8), bd=0, highlightthickness=0,
            bg=e.FONDO if encabezado else e.TARJETA,
            fg=color,
            font=(e.familia_texto(), -self._px(self._tam_tabla), "bold" if encabezado else "normal"))

    def _dibujar_encabezado(self):
        alto = self._px(self.ALTO_ENCABEZADO)
        ancho = self._px(self.ancho_tabla + self.ANCHO_ICONOS)
        self._marco_encabezado = tk.Frame(self, bg=e.FONDO, width=ancho, height=alto)
        self._marco_encabezado.place(x=self._px(self.MARGEN), y=self._px(self.Y_TABLA))
        bordes = self._bordes_columnas()
        for i, campo in enumerate(self.controller.campos_tabla):
            self._celda(self._marco_encabezado, campo, campo.encabezado,
                        bordes[i], bordes[i + 1], True
                        ).place(x=bordes[i], y=0, width=bordes[i + 1] - bordes[i], height=alto - 1)
        tk.Frame(self._marco_encabezado, bg=e.BORDE_FUERTE).place(x=0, y=alto - 1, width=ancho, height=1)

    @staticmethod
    def _formatear(campo, texto):
        """Los precios se muestran como moneda ($2,899.00); el formulario conserva 2899.00."""
        if campo.tipo == "decimal" and texto:
            try:
                return f"${Decimal(texto):,.2f}"
            except InvalidOperation:
                pass
        return texto

    def _al_teclear(self, _evento=None):
        """Busca mientras se escribe (con una pausa de 250 ms para no consultar en cada tecla).
        Si se borra el texto, vuelve la lista completa."""
        if self._busqueda_pendiente is not None:
            self.after_cancel(self._busqueda_pendiente)
        self._busqueda_pendiente = self.after(250, self._buscar_al_teclear)

    def _buscar_al_teclear(self):
        self._busqueda_pendiente = None
        if self.buscador.get().strip() != self._filtro_aplicado:
            self._cargar()

    def destroy(self):
        if self._busqueda_pendiente is not None:
            self.after_cancel(self._busqueda_pendiente)
            self._busqueda_pendiente = None
        if self._redimension_pendiente is not None:
            self.after_cancel(self._redimension_pendiente)
            self._redimension_pendiente = None
        super().destroy()

    def _cargar(self):
        self._filtro_aplicado = self.buscador.get().strip()
        try:
            self._filas = self.controller.listar(
                self.buscador.get(), self.estatus if self.controller.tiene_estatus else None)
        except ErrorBD as err:
            self._filas = []
            self._mostrar_filas()
            avisos.error(self, "No se pudo consultar", str(err))
            return
        self._mostrar_filas()

    def _mostrar_filas(self):
        """Dibuja las filas ya consultadas (self._filas) y el contador."""
        self._fila_activa = None
        for hijo in self.cuerpo.winfo_children():
            hijo.destroy()
        filas = self._filas

        for id_, textos in filas[:self.MAX_FILAS]:
            self._dibujar_fila(id_, textos)

        total = len(filas)
        if total == 0:
            nombre = self._nombre_lista()
            if self._filtro_aplicado:
                mensaje = f"Sin resultados para «{self._filtro_aplicado}»."
            elif self.estatus == "B" and self.controller.tiene_estatus:
                mensaje = f"No hay {nombre}."
            else:
                mensaje = f"Aún no hay {nombre}."
                if self.controller.puede("agregar"):
                    mensaje += " Presiona Agregar para comenzar."
            ctk.CTkLabel(self.cuerpo, text=mensaje, font=e.fuente_texto(15),
                         text_color=e.TEXTO_SUAVE).pack(pady=70)
            self.contador.configure(text="")
        else:
            self.contador.configure(
                text=f"Mostrando {min(total, self.MAX_FILAS)} de {total} {self._nombre_lista()}")

    def _nombre_lista(self):
        nombre = self.controller.TITULO.lower()
        if self.controller.tiene_estatus:
            nombre += " activos" if self.estatus == "V" else " inactivos"
        return nombre

    def _dibujar_fila(self, id_, textos):
        alto = self._px(self.ALTO_FILA)
        ancho = self._px(self.ancho_tabla + self.ANCHO_ICONOS)
        fila = tk.Frame(self.cuerpo, bg=e.TARJETA, height=alto, width=ancho)
        fila.pack(anchor="w")
        bordes = self._bordes_columnas()
        celdas = []
        for i, (campo, texto) in enumerate(zip(self.controller.campos_tabla, textos)):
            celda = self._celda(fila, campo, self._formatear(campo, texto), bordes[i], bordes[i + 1])
            celda.place(x=bordes[i], y=0, width=bordes[i + 1] - bordes[i], height=alto - 1)
            celdas.append(celda)
        tk.Frame(fila, bg=e.BORDE).place(x=0, y=alto - 1, width=ancho, height=1)

        def icono_boton(archivo, posicion_x, comando):
            # CTkButton sí se escala solo (tamaño y posición), por eso va en píxeles de diseño.
            boton_icono = ctk.CTkButton(
                fila, text="", image=icono(archivo, 20, color=e.ICONO), width=30,
                height=30, corner_radius=6, border_width=0, fg_color="transparent",
                bg_color=e.TARJETA, hover_color=e.HOVER_SUAVE, command=comando)
            boton_icono.place(x=posicion_x, y=11)
            return boton_icono

        reactivar = self.controller.tiene_estatus and self.estatus == "B"
        botones = []                      # según el rol: lápiz = editar, papelera = baja / eliminar
        if self.controller.puede("editar"):
            botones.append(icono_boton("icono_lapiz.png", self.ancho_tabla + 2, lambda: self._editar(id_)))
        if self.controller.puede("baja"):
            botones.append(icono_boton("icono_restaurar.png" if reactivar else "icono_basura.png",
                                       self.ancho_tabla + 32, lambda: self._eliminar(id_)))

        partes = (fila, celdas, botones)
        for celda in celdas:
            celda.bind("<Enter>", lambda _ev, p=partes: self._resaltar(p))
        fila.bind("<Leave>", lambda _ev, p=partes: self._soltar(p))

    @staticmethod
    def _pintar(partes, color):
        fila, celdas, botones = partes
        fila.configure(bg=color)
        for celda in celdas:
            celda.configure(bg=color)
        for boton_icono in botones:
            boton_icono.configure(bg_color=color)

    def _resaltar(self, partes):
        if self._fila_activa is partes:
            return
        if self._fila_activa is not None:
            self._pintar(self._fila_activa, e.TARJETA)
        self._pintar(partes, e.FILA_HOVER)
        self._fila_activa = partes

    def _soltar(self, partes):
        """Quita el resaltado solo si el puntero salió de la fila (no si pasó a una de sus celdas)."""
        fila = partes[0]
        try:
            bajo_puntero = fila.winfo_containing(*fila.winfo_pointerxy())
        except (KeyError, tk.TclError):
            bajo_puntero = None
        if bajo_puntero is not None and str(bajo_puntero).startswith(str(fila)):
            return
        if self._fila_activa is partes:
            self._pintar(partes, e.TARJETA)
            self._fila_activa = None

    def _agregar(self):
        self.app.ir_formulario(self.controller)

    def _editar(self, id_):
        try:
            valores = self.controller.obtener(id_)
        except ErrorBD as err:
            avisos.error(self, "No se pudo consultar", str(err))
            return
        if valores is None:
            avisos.error(self, "No encontrado", f"El {self.controller.SINGULAR} ya no existe.")
            self._cargar()
            return
        self.app.ir_formulario(self.controller, id_, valores)

    def _eliminar(self, id_):
        if self.controller.tiene_estatus:
            activar = self.estatus == "B"
            avisos.confirmar_estatus(self, self.controller.SINGULAR, id_, activar,
                                     lambda: self._cambiar_estatus(id_, activar))
        else:
            avisos.confirmar_eliminar(self, self.controller.SINGULAR, id_,
                                      lambda: self._confirmar_eliminar(id_))

    def _cambiar_estatus(self, id_, activar):
        try:
            self.controller.cambiar_estatus(id_, activar)
        except ErrorBD as err:
            avisos.error(self, "No se pudo actualizar", str(err))
            return
        self._cargar()
        avisos.exito(self, f"El {self.controller.SINGULAR} quedó {'Activo' if activar else 'Inactivo'}.")

    def _confirmar_eliminar(self, id_):
        try:
            self.controller.eliminar(id_)
        except ErrorBD as err:
            avisos.error(self, "No se pudo eliminar", str(err))
            return
        self._cargar()
        avisos.exito(self, f"El {self.controller.SINGULAR} se eliminó correctamente.")
