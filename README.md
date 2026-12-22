# API de Tareas

API REST para gestionar tareas, hecha con **FastAPI** y **SQLite**.

## Estructura

```
Api-tareas/
├── app/
│   ├── main.py          # Crea la app, crea las tablas al arrancar y registra las rutas
│   ├── database.py      # Conexión con SQLite y sesión por petición
│   ├── models.py        # Tabla "tareas" (SQLAlchemy)
│   ├── schemas.py       # Forma de los datos que entran y salen (Pydantic)
│   └── routers/
│       └── tareas.py    # Rutas /tareas
├── tests/
│   ├── conftest.py      # Prepara una base de datos en memoria para cada prueba
│   └── test_tareas.py   # Pruebas de todas las rutas
├── Dockerfile           # Receta de la imagen de Docker
├── compose.yaml         # Arranque con Docker Compose
├── pyproject.toml       # Configuración de pytest y Ruff
├── requirements.txt     # Dependencias de la API
└── requirements-dev.txt # Dependencias de desarrollo (pytest, Ruff)
```

Cómo viaja una petición:

```
Cliente ─▶ routers/tareas.py ─▶ schemas.py (valida el JSON)
                    │
                    ▼
              database.py + models.py ─▶ tareas.db
```

## Rutas

| Método   | Ruta                   | Qué hace                                   | Éxito |
|----------|------------------------|--------------------------------------------|-------|
| `POST`   | `/tareas`              | Crea una tarea                             | 201   |
| `GET`    | `/tareas`              | Lista las tareas (`?completada=true/false` para filtrar) | 200 |
| `GET`    | `/tareas/{id}`         | Consulta una tarea                         | 200   |
| `PUT`    | `/tareas/{id}`         | Reemplaza título y descripción             | 200   |
| `PATCH`  | `/tareas/{id}/estado`  | Marca como completada o pendiente          | 200   |
| `DELETE` | `/tareas/{id}`         | Elimina una tarea                          | 204   |

Errores:

- `404`: la tarea no existe. Ejemplo: `{"detail": "No existe ninguna tarea con id 7"}`.
- `422`: los datos no son válidos. Puede ser porque falta el título, está vacío, supera los 100 caracteres, hay un campo desconocido, etc.

## Puesta en marcha (Windows, PowerShell)

Desde la carpeta del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
fastapi dev app/main.py
```

Después abre http://127.0.0.1:8000/docs. La base de datos `tareas.db` se crea sola al arrancar, en la carpeta desde la que lanzas el servidor.

## Con Docker

Solo necesitas Docker Desktop abierto; no hace falta tener Python instalado.

```powershell
docker compose up -d --build   # construye la imagen y arranca la API en segundo plano
docker compose logs -f api     # ver los logs (Ctrl + C para salir)
docker compose down            # parar y borrar el contenedor (los datos se conservan)
docker compose down -v         # parar y borrar también los datos
```

La API queda en http://127.0.0.1:8000/docs. La base de datos vive en el volumen `datos`, fuera del contenedor, así que sobrevive aunque el contenedor se borre o se reconstruya.

Archivos:

- `Dockerfile`: receta para construir la imagen (Python 3.13 + dependencias + código).
- `.dockerignore`: lo que no se copia a la imagen (`.venv`, `.git`, tests, bases de datos locales…).
- `compose.yaml`: cómo arrancarla (puerto 8000 y volumen para los datos).

> No uses `fastapi dev` y Docker a la vez: los dos usan el puerto 8000.

## Calidad: ejecútalo antes de fusionar una rama

```powershell
pytest
ruff check .
ruff format --check .
```

- `pytest` ejecuta las pruebas.
- `ruff check` busca errores y problemas de estilo.
- `ruff format --check` comprueba el formato.

Si `ruff format --check` falla, `ruff format .` lo corrige.
