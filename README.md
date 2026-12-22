# API de Tareas

API REST para gestionar tareas, hecha con **FastAPI** y **SQLite**. Cada usuario tiene una cuenta y solo ve sus propias tareas.

## Estructura

```
Api-tareas/
├── app/
│   ├── main.py          # Crea la app y registra las rutas
│   ├── config.py        # Configuración leída de variables de entorno (SECRET_KEY…)
│   ├── database.py      # Conexión con SQLite, sesión por petición y fechas en UTC
│   ├── models.py        # Tablas "usuarios" y "tareas" (SQLAlchemy)
│   ├── schemas.py       # Forma de los datos que entran y salen (Pydantic)
│   ├── seguridad.py     # Contraseñas, tokens JWT y quién es el usuario actual
│   └── routers/
│       ├── usuarios.py  # Registro, inicio de sesión y /usuarios/me
│       └── tareas.py    # Rutas /tareas
├── migrations/          # Migraciones de Alembic (historial de cambios de las tablas)
│   └── versions/
├── tests/
│   ├── conftest.py      # Base de datos en memoria y clientes con sesión iniciada
│   ├── test_tareas.py
│   └── test_usuarios.py
├── .github/workflows/ci.yml  # Comprobaciones automáticas en GitHub
├── alembic.ini          # Configuración de Alembic
├── Dockerfile / compose.yaml / .dockerignore
├── .env.example         # Plantilla de variables secretas (copiar a .env)
├── pyproject.toml       # Configuración de pytest y Ruff
├── requirements.txt     # Dependencias de la API
└── requirements-dev.txt # Dependencias de desarrollo (pytest, Ruff)
```

Cómo viaja una petición a `/tareas`:

```
Cliente ─▶ seguridad.py (¿token válido? ¿quién es?) ─▶ routers/tareas.py
                                                          │
                                        schemas.py (valida el JSON)
                                                          │
                                       database.py + models.py ─▶ tareas.db
```

## Rutas

| Método   | Ruta                   | Qué hace                                   | Éxito | ¿Token? |
|----------|------------------------|--------------------------------------------|-------|---------|
| `POST`   | `/usuarios`            | Crea una cuenta                            | 201   | No      |
| `POST`   | `/auth/token`          | Inicia sesión y devuelve un token          | 200   | No      |
| `GET`    | `/usuarios/me`         | Tus datos                                  | 200   | Sí      |
| `POST`   | `/tareas`              | Crea una tarea                             | 201   | Sí      |
| `GET`    | `/tareas`              | Lista tus tareas (ver filtros abajo)       | 200   | Sí      |
| `GET`    | `/tareas/{id}`         | Consulta una tarea                         | 200   | Sí      |
| `PUT`    | `/tareas/{id}`         | Reemplaza título y descripción             | 200   | Sí      |
| `PATCH`  | `/tareas/{id}/estado`  | Marca como completada o pendiente          | 200   | Sí      |
| `DELETE` | `/tareas/{id}`         | Elimina una tarea                          | 204   | Sí      |

Filtros de `GET /tareas` (se pueden combinar):

- `completada=true|false`: solo completadas o solo pendientes.
- `buscar=texto`: busca en el título y la descripción, sin distinguir mayúsculas.
- `limit=20`: cuántas tareas devolver (de 1 a 100, por defecto 20).
- `offset=0`: cuántas saltar. Ejemplo: `limit=10&offset=20` devuelve la tercera página.

Errores:

- `401`: falta el token, es falso o ha caducado (dura 30 minutos), o el email o la contraseña no son correctos.
- `404`: la tarea no existe o es de otro usuario.
- `409`: ya hay una cuenta con ese email.
- `422`: datos no válidos (título vacío o demasiado largo, email mal escrito, contraseña de menos de 8 caracteres, campo desconocido…).

Las fechas se devuelven en **UTC** (terminan en `Z`).

### Probar con /docs

1. `POST /usuarios` → *Try it out* → crea tu cuenta.
2. Pulsa el botón **Authorize** (arriba a la derecha) y escribe tu email en *username* y tu contraseña. Deja el resto vacío.
3. Ya puedes usar las rutas de `/tareas`. El candado cerrado indica que se envía el token.

## Puesta en marcha (Windows, PowerShell)

Desde la carpeta del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
alembic upgrade head
fastapi dev app/main.py
```

`alembic upgrade head` crea las tablas, o las actualiza si alguien añadió una migración nueva. Ejecútalo cada vez que traigas cambios que incluyan archivos nuevos en `migrations/versions/`.

En local, la API usa una `SECRET_KEY` de desarrollo. En producción hay que definir una de verdad (ver Docker).

### Webs que pueden usar la API (CORS)

Los navegadores bloquean las peticiones de una web a otra dirección salvo que la API lo permita. Por defecto se permite la web de Angular en desarrollo (`http://localhost:4200`). Para añadir otras, define la variable `ORIGENES_PERMITIDOS` con las direcciones separadas por comas:

```powershell
$env:ORIGENES_PERMITIDOS = "http://localhost:4200,https://mi-web.com"
```

## Cambiar las tablas: migraciones con Alembic

Ejemplo para añadir un campo `prioridad` a las tareas:

1. Añade la columna en `app/models.py` y el campo en `app/schemas.py`.
2. Genera la migración comparando los modelos con la base de datos:
   ```powershell
   alembic revision --autogenerate -m "añadir prioridad a tareas"
   ```
3. **Revisa** el archivo nuevo de `migrations/versions/`. Alembic no adivina qué hacer con los datos existentes; por ejemplo, qué prioridad dar a las tareas antiguas.
4. Aplícala:
   ```powershell
   alembic upgrade head
   ```

Comandos útiles:

```powershell
alembic current         # en qué migración está tu base de datos
alembic history         # lista de migraciones
alembic downgrade -1    # deshace la última
alembic check           # avisa si los modelos tienen cambios sin migración
```

## Con Docker

Solo necesitas Docker Desktop abierto; no hace falta tener Python instalado.

La primera vez, crea el archivo `.env` con una clave secreta (este archivo no se sube a Git):

```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Pega la clave generada como valor de `SECRET_KEY` en `.env`. Después:

```powershell
docker compose up -d --build   # construye la imagen y arranca la API en segundo plano
docker compose logs -f api     # ver los logs (Ctrl + C para salir)
docker compose down            # parar y borrar el contenedor (los datos se conservan)
docker compose down -v         # parar y borrar también los datos
```

Al arrancar, el contenedor aplica las migraciones pendientes y después inicia la API en http://127.0.0.1:8000/docs. La base de datos vive en el volumen `datos`, así que sobrevive aunque el contenedor se borre o se reconstruya.

> No uses `fastapi dev` y Docker a la vez: los dos usan el puerto 8000.

## Calidad: ejecútalo antes de fusionar una rama

```powershell
pytest
ruff check .
ruff format --check .
alembic check
```

- `pytest` ejecuta las pruebas.
- `ruff check` busca errores y problemas de estilo.
- `ruff format --check` comprueba el formato. Si falla, `ruff format .` lo corrige.
- `alembic check` avisa si cambiaste los modelos y olvidaste crear la migración.

En GitHub, el archivo `.github/workflows/ci.yml` ejecuta estas comprobaciones automáticamente en cada Pull Request y comprueba que la imagen de Docker se construye.
