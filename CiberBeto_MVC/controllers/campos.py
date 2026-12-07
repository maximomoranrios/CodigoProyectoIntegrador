from datetime import date
from decimal import Decimal

from controllers import validaciones as v


ESTATUS = {"V": "Activo", "B": "Inactivo"}


class Campo:
    TIPOS = ("texto", "telefono", "correo", "entero", "decimal", "fecha", "catalogo", "estatus", "lista",
             "usuario", "password")

    def __init__(self, clave, etiqueta, tipo="texto", ejemplo="", ayuda="",
                 max_len=100, minimo=0, opciones=None, columna=0,
                 encabezado=None, peso=1, en_formulario=True, en_tabla=True, solo_admin=False):
        """
        clave       nombre de la columna en la BD
        etiqueta    texto sobre el campo en el formulario
        ejemplo     texto gris dentro del campo vacío
        ayuda       texto pequeño debajo del campo
        columna     0 = columna izquierda del formulario, 1 = derecha
        encabezado  título en la tabla (por defecto, la etiqueta)
        peso        ancho relativo de la columna en la tabla
        en_formulario  False para columnas que solo se muestran en la tabla (ej. estatus)
        en_tabla    False para campos que solo existen en el formulario
        solo_admin  True para campos del formulario que solo ve y llena el Administrador
        tipo "password"  campo de contraseña (oculta lo escrito; vacío = conservar la actual)
        tipo "usuario"   nombre de usuario para iniciar sesión (único)
        tipo "lista"  desplegable cuyas opciones las da el controlador (opciones())
        """
        assert tipo in self.TIPOS, tipo
        self.clave, self.etiqueta, self.tipo = clave, etiqueta, tipo
        self.ejemplo, self.ayuda = ejemplo, ayuda
        self.max_len, self.minimo, self.opciones = max_len, minimo, opciones
        self.columna, self.peso = columna, peso
        self.encabezado = encabezado or etiqueta
        self.en_formulario, self.en_tabla = en_formulario, en_tabla
        self.solo_admin = solo_admin

    def validar(self, valor):
        if self.tipo == "texto":
            return v.texto_requerido(valor, self.max_len)
        if self.tipo == "telefono":
            return v.telefono(valor)
        if self.tipo == "correo":
            return v.correo(valor)
        if self.tipo == "usuario":
            return v.usuario(valor)
        if self.tipo == "password":
            return v.password_opcional(valor)
        if self.tipo == "lista":
            if not (valor or "").strip():
                raise v.ErrorValidacion("Selecciona una opción de la lista.")
            return valor.strip()
        if self.tipo == "entero":
            return v.entero(valor, self.minimo)
        if self.tipo == "decimal":
            return v.decimal_positivo(valor)
        if self.tipo == "fecha":
            return v.fecha_pasada_o_hoy(valor)
        return v.de_catalogo(valor, self.opciones or [])

    def a_texto(self, valor):
        if valor is None:
            return ""
        if self.tipo == "estatus":
            return ESTATUS.get(valor, str(valor))
        if isinstance(valor, date):
            return valor.strftime("%d/%m/%Y")
        if isinstance(valor, Decimal) or self.tipo == "decimal":
            return f"{Decimal(valor):.2f}"
        return str(valor)
