# Taller 9: producto mínimo viable

Curso: Lógica y programación. Mecánica: Niveles.

## Actividad 1. Entrada del niño

**Objetivo:** implementar el ingreso del niño con código de clase, alias y uno de los seis avatares oficiales, respaldado por sesión firmada de Starlette.

**Herramienta y modelo:** Antigravity / Copilot con Gemini.

**Prompt:**

```
## Rol
Actúa como desarrollador web con experiencia en FastAPI, Jinja2 y sesiones de Starlette.

## Objetivo
Implementar la entrada del niño: el niño escribe el código de la clase, elige su alias en la lista de niños de esa clase y elige uno de los 6 avatares; la aplicación guarda el avatar y abre una sesión.

## Contexto
Lee AGENTS.md, specs/spec.md, specs/respuestas-cliente.md, app/main.py, app/modelos/__init__.py, app/rutas/paginas.py, app/templates/base.html, app/static/estilos.css, tests/aceptacion/conftest.py y tests/aceptacion/test_ingreso_nino.py. Las pruebas son el contrato: si el código y la prueba no coinciden, se corrige el código.
Contrato:
- La sesión se maneja con SessionMiddleware de Starlette, registrado en app/main.py con secret_key igual a os.getenv("SECRET_KEY") o, si la variable no existe, una clave temporal generada con secrets.token_urlsafe(32).
- GET /api/clases/{codigo}/ninos: 200 con [{"id", "alias", "avatar"}] de los niños de la clase, ordenados por id, o 404 si el código no existe.
- POST /api/ingreso con {"codigo", "nino_id", "avatar"}: guarda el avatar del niño, guarda nino_id en request.session y responde 200 con {"id", "alias", "avatar"}. Responde 422 si el avatar no es colibri, tortuga, delfin, jaguar, buho o rana, y 404 si la clase no existe o el niño no pertenece a ella.
- GET /api/yo: 200 con {"id", "alias", "avatar"} del niño de la sesión, o 401 sin sesión.
- POST /api/salida: 204 y borra nino_id de la sesión.
- GET /entrar: página con un formulario que pide el código en un campo name="codigo" y lleva a /entrar/{codigo}, con el código convertido a mayúsculas.
- GET /entrar/{codigo}: página con los alias de la clase como opciones y los 6 avatares como imágenes /static/avatares/{avatar}.svg. Al enviarla, POST /entrar/{codigo} guarda el avatar, abre la sesión y redirige con 303 a /juego. Si el código no existe, se muestra de nuevo el formulario de /entrar con un aviso.

## Restricciones
- La función nino_actual, que lee la sesión y responde 401 si no hay niño, va en un archivo nuevo app/rutas/dependencias.py, junto con la dependencia de la sesión de base de datos SesionDep = Annotated[Session, Depends(obtener_sesion)], con obtener_sesion importada de app.db, porque las pruebas reemplazan esa función. Ambas dependencias se usan con Annotated.
- La lógica va en app/servicios/ninos.py; las rutas de la API van en app/rutas/ninos.py con tags=["Niños"]; las páginas van en app/rutas/paginas.py y sus plantillas en app/templates, extendiendo base.html y usando las clases de estilos.css.
- Las páginas obtienen la sesión de base de datos con la misma dependencia de la API, para que las pruebas usen su base de datos en memoria.
- Los campos de formulario se reciben con Annotated, por ejemplo Annotated[int, Form()] o Annotated[str, Form()], que es la forma recomendada por FastAPI y evita el aviso B008 de Ruff.
- No modifiques ningún archivo de la carpeta tests ni agregues otras dependencias aparte de itsdangerous>=2.1,<3.0 en requirements.txt.

## Formato de salida
Antes de escribir código, muestra el plan con las rutas completas de los archivos y espera mi aprobación.

## Ejemplo
Con la clase de la carga inicial, cuyo código es ROBOT7, POST /api/ingreso con {"codigo": "ROBOT7", "nino_id": 1, "avatar": "jaguar"} responde 200 con {"id": 1, "alias": "Lobo", "avatar": "jaguar"}, y después GET /api/yo responde lo mismo.

## Criterio de éxito
python -m pytest -v pasa todas las pruebas, incluidas las de tests/aceptacion/test_ingreso_nino.py, y ruff check . no reporta errores.
```

**Resultado:** se implementaron `app/rutas/dependencias.py`, `app/servicios/ninos.py`, `app/rutas/ninos.py`, las vistas `/entrar` y `/entrar/{codigo}` con sus plantillas y `SessionMiddleware` en `app/main.py`. Las 31 pruebas pasaron y Ruff reportó cero errores; se integró en `main` mediante el PR #3 y quedó desplegado en Render.

## Actividad 2. Pantalla de juego

**Objetivo:** implementar la pantalla de juego para listar actividades, responder preguntas con retroalimentación inmediata en el servidor y registrar cada intento con hora de Colombia.

**Herramienta y modelo:** Antigravity / Copilot con Gemini.

**Prompt:**

```
## Rol
Actúa como desarrollador web con experiencia en FastAPI, SQLModel, Jinja2 y JavaScript.

## Objetivo
Implementar la pantalla de juego: el niño ve las actividades, responde las preguntas de una actividad, sabe de inmediato si acertó y, al terminar, se registra su intento.

## Contexto
Lee AGENTS.md, specs/spec.md, specs/respuestas-cliente.md, app/modelos/__init__.py, app/rutas/dependencias.py, app/rutas/paginas.py, app/servicios/actividades.py, app/templates/base.html, app/static/estilos.css, tests/aceptacion/conftest.py y tests/aceptacion/test_juego.py. Las pruebas son el contrato: si el código y la prueba no coinciden, se corrige el código.
Contrato:
- Todas las rutas de este contrato requieren un niño en la sesión: sin él, la API responde 401 y las páginas redirigen con 303 a /entrar.
- GET /api/actividades/{id}/jugar: 200 con {"id", "titulo", "descripcion", "preguntas": [{"id", "enunciado", "opciones"}]}, sin la respuesta correcta en ninguna parte, o 404 si la actividad no existe.
- POST /api/actividades/{id}/respuestas con {"pregunta_id", "respuesta"}: 200 con {"correcta", "respuesta_correcta"}, o 404 si la pregunta no pertenece a la actividad.
- POST /api/intentos con {"actividad_id", "aciertos", "total", "duracion_segundos"}: guarda el intento del niño de la sesión y responde 201 con {"id", "actividad_id", "aciertos", "total", "porcentaje", "fecha"}. Responde 422 si aciertos es negativo o mayor que total, si total es menor que 1 o si duracion_segundos es negativa, y 404 si la actividad no existe.
- GET /juego: página que saluda al niño por su alias, muestra su avatar, lista las actividades en orden con un enlace a /juego/{id} y tiene un botón Salir que envía POST /salir, que cierra la sesión y redirige con 303 a /entrar.
- GET /juego/{id}: página de la actividad que carga app/static/juego.js. El script pide las preguntas a /jugar, muestra una pregunta a la vez con un botón por opción, envía cada respuesta a /respuestas, muestra «¡Muy bien!» o la respuesta correcta y, al terminar, envía el intento con la duración en segundos y muestra los aciertos.

## Restricciones
- La revisión de cada respuesta la hace el servidor: juego.js nunca recibe la respuesta correcta antes de que el niño responda.
- La lógica va en app/servicios/juego.py y las rutas de la API en app/rutas/juego.py, con tags=["Juego"] y el niño recibido con la dependencia nino_actual.
- La fecha del intento se guarda en hora de Colombia, sin zona horaria, con una función ahora_colombia() de un archivo nuevo app/servicios/fechas.py que usa timezone(timedelta(hours=-5)). En el modelo Intento, el campo fecha se declara con sa_column=Column(DateTime), porque las versiones recientes de SQLModel rechazan las fechas sin zona horaria en una columna declarada de otra forma.
- Las validaciones del intento se declaran en un esquema de Pydantic, para que FastAPI responda 422.
- Las plantillas de las páginas se llaman app/templates/juego.html y app/templates/jugar.html.
- No modifiques ningún archivo de la carpeta tests ni requirements.txt.

## Formato de salida
Antes de escribir código, muestra el plan con las rutas completas de los archivos y espera mi aprobación.

## Ejemplo
Si la pregunta 2, «El robot mira hacia arriba y debe mirar hacia la derecha. ¿Qué instrucción usa?», tiene la respuesta correcta Girar, POST /api/actividades/1/respuestas con {"pregunta_id": 2, "respuesta": "Avanzar"} responde {"correcta": false, "respuesta_correcta": "Girar"}.

## Criterio de éxito
python -m pytest -v pasa todas las pruebas, incluidas las de tests/aceptacion/test_juego.py, y ruff check . no reporta errores.
```

**Resultado:** se implementaron `app/servicios/fechas.py`, `app/servicios/juego.py`, `app/rutas/juego.py`, `app/static/juego.js`, las plantillas `juego.html` y `jugar.html`, y el ajuste de `Intento.fecha` con `sa_column=Column(DateTime, nullable=False)`. Las 46 pruebas pasaron en verde y `ruff check .` aprobó sin advertencias.

## Actividad 3. Regla de la mecánica

**Objetivo:** aplicar el recorrido de Niveles y abrir el nivel siguiente al alcanzar 80 %.

**Herramienta y modelo:** Antigravity / Copilot con Gemini.

**Prompt:**

```
Implementa app/servicios/mecanica.py con UMBRAL_DESBLOQUEO = 80,
niveles_abiertos(sesion, nino_id), al_registrar_intento(sesion, nino_id) y
progreso(sesion, nino_id). El nivel con menor orden siempre está abierto.
El mejor intento de cada actividad abre la siguiente sin volver a cerrar niveles.
Expone GET /api/progreso y muestra enlaces solo para niveles abiertos.
```

**Resultado:** la mecánica Niveles quedó implementada y las pruebas de progreso pasaron en verde.

## Actividad 4. Acceso del docente

**Objetivo:** proteger la gestión de actividades mediante una cuenta docente autenticada.

**Herramienta y modelo:** Antigravity / Copilot con Gemini.

**Prompt:**

```
Implementa Docente, hashes PBKDF2 con 600000 iteraciones y funciones crear_docente
y autenticar. Agrega ingreso y salida por API y página, protege POST, PUT y DELETE
de /api/actividades y conserva GET público. Crea el docente inicial desde la variable
de entorno DOCENTE_CONTRASENA sin escribir la contraseña en archivos.
```

**Resultado:** el modelo, los servicios de seguridad y las rutas protegidas quedaron implementados.

## Actividad 5. Reporte de progreso

**Objetivo:** mostrar a la persona docente los intentos y el tiempo de juego de cada niño.

**Herramienta y modelo:** Antigravity / Copilot con Gemini.

**Prompt:**

```
Implementa app/servicios/reporte.py con una fila por niño, conteo de intentos,
actividades completadas sin repetir y suma de duración. Agrega GET /api/reporte,
GET /docente/reporte, filtro por alias y una plantilla con tiempo en minutos.
Protege el acceso con la sesión del docente.
```

**Resultado:** el reporte por niño, el filtro y la salida de sesión quedaron implementados.

## Actividad 6. Versión 1.0

**Objetivo:** documentar y publicar la versión estable del producto mínimo viable.

**Herramienta y modelo:** Antigravity / Copilot con Gemini.

**Prompt:**

```
Actualiza README.md con las ocho secciones definidas, establece VERSION = "1.0.0",
completa STATE.md y agrega una lección real a AGENTS.md. Verifica todas las historias
en Render y prepara la etiqueta v1.0 sin incluir contraseñas en la documentación.
```

**Resultado:** la documentación y el estado de la versión 1.0 quedaron preparados para integración.
