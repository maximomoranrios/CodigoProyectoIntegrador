from controllers import sesion
from controllers.sesion import ErrorPermiso
from controllers.validaciones import ErrorValidacion


class BaseController:
    """Lógica común de los módulos.

    RELACIONES          {clave_del_campo: Modelo}: campos "lista" que guardan el id de otra
                        tabla (el formulario muestra "3 - Nombre" y se convierte a 3 al guardar).
    CAMPO_RESPONSABLE   campo con el empleado que registra el elemento (o None). El
                        Administrador lo elige en el formulario (por defecto, él mismo);
                        para un Empleado el campo no aparece y se usa el de la sesión.
    """
    MODELO = None
    CAMPOS = ()
    TITULO = ""
    SINGULAR = ""
    RELACIONES = {}
    CAMPO_RESPONSABLE = None

    # ---- campos y permisos -------------------------------------------------

    @property
    def campos_formulario(self):
        return [c for c in self.CAMPOS
                if c.en_formulario and (sesion.es_admin() or not c.solo_admin)]

    @property
    def campos_tabla(self):
        return [c for c in self.CAMPOS if c.en_tabla]

    @property
    def tiene_estatus(self):
        return self.MODELO.COL_ESTATUS is not None

    def puede(self, accion):
        return sesion.puede(self.TITULO, accion)

    def _exigir(self, accion):
        if not self.puede(accion):
            raise ErrorPermiso("Tu rol no tiene permiso para realizar esta acción.")

    # ---- listas desplegables relacionadas ----------------------------------

    @staticmethod
    def _etiqueta(id_, nombre):
        return f"{id_} - {nombre}"

    def opciones(self, campo):
        modelo = self.RELACIONES.get(campo.clave)
        if modelo is None:
            return list(campo.opciones or [])
        return [self._etiqueta(f[modelo.COL_ID], f["nombre"]) for f in modelo.listar(estatus="V")]

    def valores_iniciales(self):
        """Valores con que se abre el formulario de registrar."""
        clave = self.CAMPO_RESPONSABLE
        if clave and sesion.es_admin():
            return {clave: self._etiqueta(sesion.id_empleado(), sesion.nombre())}
        return {}

    # ---- consulta ------------------------------------------------------------

    def listar(self, filtro="", estatus=None):
        """Devuelve [(id, [texto_col1, texto_col2, ...]), ...] ya formateado.

        estatus: "V" (Activo), "B" (Inactivo) o None para no filtrar."""
        filas = []
        for fila in self.MODELO.listar(filtro, estatus):
            textos = [c.a_texto(fila[c.clave]) for c in self.campos_tabla]
            filas.append((fila[self.MODELO.COL_ID], textos))
        return filas

    def obtener(self, id_):
        """Devuelve {clave: texto} listo para llenar el formulario, o None."""
        fila = self.MODELO.obtener(id_)
        if fila is None:
            return None
        valores = {}
        for c in self.campos_formulario:
            if c.clave not in fila:             # campo que no es columna (ej. contraseña)
                valores[c.clave] = ""
                continue
            valores[c.clave] = c.a_texto(fila[c.clave])
            modelo = self.RELACIONES.get(c.clave)
            if modelo is not None:
                relacionado = modelo.obtener(fila[c.clave]) if fila[c.clave] is not None else None
                valores[c.clave] = (self._etiqueta(relacionado[modelo.COL_ID], relacionado["nombre"])
                                    if relacionado else "")
        return valores

    # ---- validación ----------------------------------------------------------

    def validar(self, datos, id_=None):
        valores, errores = {}, {}
        for campo in self.campos_formulario:
            try:
                valores[campo.clave] = campo.validar(datos.get(campo.clave))
            except ErrorValidacion as e:
                errores[campo.clave] = str(e)
        self._validar_relaciones(valores, errores)
        self.validar_extra(valores, errores, id_)
        if errores:
            raise ErrorValidacion("Hay campos con errores.", errores)
        return valores

    def _validar_relaciones(self, valores, errores):
        """Convierte "3 - Nombre" en el id 3 y comprueba que exista."""
        for clave, modelo in self.RELACIONES.items():
            if clave not in valores or clave in errores:
                continue
            id_texto = valores[clave].split(" - ")[0].strip()
            if not id_texto.isdigit() or modelo.obtener(int(id_texto)) is None:
                etiqueta = next(c.etiqueta for c in self.CAMPOS if c.clave == clave).lower()
                errores[clave] = f"Selecciona un {etiqueta} de la lista."
            else:
                valores[clave] = int(id_texto)

    def validar_extra(self, valores, errores, id_=None):
        """Reglas que involucran varios campos. Se sobrescribe si hace falta.
        id_ es None al registrar, o el id del elemento que se actualiza."""

    def completar(self, valores, id_=None):
        """Agrega lo que el formulario no captura. Se sobrescribe si hace falta.

        Aquí se asigna el empleado de la sesión cuando el campo está oculto (rol Empleado):
        al registrar, el que inició sesión; al actualizar, se conserva el que ya tenía."""
        clave = self.CAMPO_RESPONSABLE
        if clave and clave not in valores:
            actual = self.MODELO.obtener(id_) if id_ is not None else None
            valores[clave] = (actual or {}).get(clave) or sesion.id_empleado()

    # ---- operaciones ---------------------------------------------------------

    def registrar(self, datos):
        self._exigir("agregar")
        valores = self.validar(datos)
        self.completar(valores)
        self.MODELO.insertar(valores)

    def actualizar(self, id_, datos):
        self._exigir("editar")
        valores = self.validar(datos, id_)
        self.completar(valores, id_)
        self.MODELO.actualizar(id_, valores)

    def eliminar(self, id_):
        self._exigir("baja")
        self.MODELO.eliminar(id_)

    def cambiar_estatus(self, id_, activo):
        self._exigir("baja")
        self.MODELO.cambiar_estatus(id_, "V" if activo else "B")
