CIBER BETO - Sistema de inventario (arquitectura MVC + diseño de Figma)
=======================================================================

REQUISITOS
- Python 3.10 o superior (con tkinter)
- MySQL / MariaDB
- pip install -r requirements.txt   (customtkinter, pillow, mysql-connector-python)
- Opcional: la fuente "Segoe UI" (incluida en Windows) se usa automáticamente.

PUESTA EN MARCHA
1. Ten MySQL / MariaDB encendido. No hace falta ejecutar ningún script: al iniciar,
   la aplicación crea la base "ciber_beto" y sus tablas, o actualiza las que ya existan
   (models/esquema.py).
2. (Opcional) Variables de entorno para la conexión:
   CIBERBETO_DB_HOST, CIBERBETO_DB_NAME, CIBERBETO_DB_USER, CIBERBETO_DB_PASSWORD
   Por defecto: localhost / ciber_beto / root / (sin contraseña)
3. Ejecutar desde la carpeta del proyecto:  python main.py
   Primer acceso: usuario admin / contraseña 1234 (cuenta de Administrador que se crea sola;
   cámbiala desde Empleados). Cada empleado inicia sesión con su propio usuario y contraseña.

FUNCIONAMIENTO (igual en Productos, Proveedores y Empleados)
- Productos y Empleados tienen Estatus (V = Activo, B = Inactivo). La lista muestra solo
  Activos o Inactivos según el filtro; la papelera da de baja (no borra) y, en Inactivos,
  la flecha reactiva. Proveedores no tiene estatus y sí elimina.
- Cada producto guarda su proveedor (idProveedor) y el empleado que lo registra (idEmpleado);
  cada proveedor guarda el empleado que lo registra (idEmpleado). Los formularios listan los
  proveedores y los empleados activos y las tablas muestran sus nombres (LECTURA_EXTRA en los
  modelos). Un proveedor con productos no se puede eliminar (llave foránea).
- Usuarios y roles (controllers/sesion.py, tabla PERMISOS):
    Administrador  Productos, Proveedores y Empleados, con todas las acciones. En los
                   formularios puede elegir el empleado (por defecto, él mismo).
    Empleado       Productos y Proveedores: consultar, agregar y editar. No ve el módulo
                   Empleados ni puede dar de baja / eliminar. El empleado de cada registro
                   se asigna solo con quien inició sesión (el campo no aparece) y al editar se
                   conserva el original.
- Empleados (solo Administrador): cada empleado tiene Usuario (único), Contraseña y Rol. La
  contraseña se guarda como hash (models/seguridad.py), nunca en texto plano; al editar,
  dejarla vacía conserva la actual. Solo entran empleados Activos. El administrador no puede
  darse de baja ni quitarse su propio rol.
- Datos anteriores: los productos/proveedores que ya existían quedan con proveedor/empleado
  vacío (se muestra en blanco) hasta que se editen y se elija uno. Los empleados que ya
  existían no tienen usuario: edítalos desde Empleados para darles usuario y contraseña.
- La ventana es redimensionable (y se puede maximizar); el tamaño de diseño es el mínimo. La tabla
  y el buscador crecen con la ventana, el formulario se centra y la barra lateral conserva su ancho.
- Todo ocurre en una sola ventana: las pantallas se reemplazan y los avisos
  de confirmar, error y ayuda aparecen encima, y el de éxito es una notificación
  que se oculta sola.
- Al elegir un módulo se muestra directamente la consulta (tabla).
- Buscador: filtra la tabla mientras se escribe.
- Agregar (arriba a la derecha del buscador): abre el formulario de registro.
- Lápiz (junto a cada fila): abre el mismo formulario para actualizar.
- Bote de basura (junto a cada fila): elimina, pidiendo confirmación.
- Botón "?" (esquina superior derecha): ayuda breve de formatos y uso.

ESTRUCTURA
main.py            Ventana única de la app: login -> módulos (barra lateral) -> formulario
conexionBD.py      Conexión a MySQL
assets/            Íconos PNG (lápiz, basura, calendario, papel, avisos...)

models/            Acceso a datos (SQL). Una clase por tabla.
  esquema.py         Crea/actualiza las tablas y llaves foráneas al iniciar (y garantiza el admin)
  seguridad.py       Hash de contraseñas (PBKDF2-SHA256 con sal)
  base_model.py      CRUD genérico (listar, buscar, insertar, actualizar, eliminar)
controllers/       Lógica y validaciones.
  campos.py          Clase Campo: describe cada campo (etiqueta, tipo, ayuda...)
  base_controller.py Lógica común de los módulos (relaciones, empleado de la sesión, permisos)
  sesion.py          Quién inició sesión y la tabla de privilegios por rol (PERMISOS)
  auth_controller.py Inicio de sesión contra la tabla empleados
  validaciones.py    Validadores reutilizables
views/             Ventanas (CustomTkinter), sin SQL
  estilos.py         Colores y tipografías del diseño (cambiar el aspecto aquí)
  componentes.py     Botones y campos con el estilo del diseño
  avisos.py          Ventanas de aviso (confirmar, éxito, error, ayuda...)
  crud_view.py       Pantalla de consulta (tabla, buscador, lápiz, basura); sirve a todos los módulos
  form_view.py       Pantalla de registrar / actualizar
  barra_view.py      Barra lateral de navegación (módulos según el rol, usuario actual, Cerrar sesión)
  login_view.py

CÓMO CAMBIAR O AGREGAR COSAS
- Agregar un campo a un módulo: línea en ESQUEMA (models/esquema.py), nombre en la lista
  COLUMNAS del modelo y un Campo(...) en su controlador. La tabla y el
  formulario se actualizan solos.
- Agregar un módulo nuevo (ej. "Clientes"): crear su modelo y su controlador
  (con CAMPOS), y agregar una fila a SECCIONES en views/barra_view.py (con su ícono en assets/).
- Cambiar colores o fuentes: views/estilos.py
- Cambiar los tipos de artículo: TIPOS_ARTICULO en controllers/producto_controller.py
- Cambiar qué puede hacer cada rol o agregar un rol: PERMISOS y ROLES en controllers/sesion.py
  (y la lista de roles del ENUM empleados.rol en models/esquema.py).
- Relacionar un campo con otra tabla: RELACIONES = {"idX": ModeloX} en el controlador, la columna
  en ESQUEMA y un Campo(..., "lista") (ver ProductoController).

PENDIENTES
- (ninguno por ahora)

NOTA SOBRE LA ESCALA DE PANTALLA (Windows al 125 % / 150 %)
- CustomTkinter escala sus widgets solo, pero los tk.Frame / tk.Label de la tabla
  (views/crud_view.py) no: usan self._px(...) para convertir píxeles de diseño a
  píxeles reales. Si agregas widgets tk "puros", conviértelos igual.
