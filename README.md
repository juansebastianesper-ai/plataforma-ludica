# Descripción

Plataforma web lúdica para el curso Lógica y programación, organizada mediante la mecánica Niveles.

# Funcionalidades

- H1: el docente crea, consulta, actualiza y elimina actividades protegidas.
- H2: la aplicación carga una clase, niños y actividades iniciales sin duplicados.
- H3: el niño ingresa con código de clase, alias y avatar.
- H4: el niño responde preguntas y recibe retroalimentación inmediata.
- H5: los niveles se abren al alcanzar 80 % y no vuelven a cerrarse.
- H6: el docente consulta intentos, actividades completadas y tiempo de juego.

# Requisitos

- Python 3.11 o superior.
- Dependencias de `requirements.txt` y `requirements-dev.txt`.
- Navegador compatible con PWA.

# Ejecución local

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
$env:DOCENTE_CONTRASENA = "[contraseña del docente]"
uvicorn app.main:app --reload
```

# Pruebas

```powershell
python -m pytest -v
ruff check .
```

# Despliegue

El despliegue se configura en Render con `render.yaml` y se publica desde la rama `main`.

# Dirección pública

https://plataforma-ludica.onrender.com

# Limitaciones conocidas

- SQLite es temporal en el plan gratuito de Render y puede borrarse al desplegar o tras inactividad, eliminando intentos mientras el contenido inicial y el docente se recrean.
- `GET /api/actividades` es público y devuelve las respuestas correctas de las preguntas.
- Los aciertos se reciben desde el navegador y deben validarse en el servidor.
