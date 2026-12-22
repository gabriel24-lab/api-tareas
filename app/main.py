"""Punto de entrada de la API: crea la aplicación y registra las rutas.

Las tablas no se crean aquí: las crea Alembic con `alembic upgrade head`.
"""

from fastapi import FastAPI

from app.routers import tareas, usuarios

app = FastAPI(
    title="API de Tareas",
    version="0.2.0",
    description=(
        "API para gestionar tareas. Regístrate en `POST /usuarios`, "
        "pulsa **Authorize** e inicia sesión con tu email y contraseña."
    ),
)

app.include_router(usuarios.router)
app.include_router(tareas.router)


@app.get("/", tags=["General"])
def inicio():
    return {"mensaje": "API de tareas funcionando"}


@app.get("/info", tags=["General"])
def info():
    return {"nombre": "API de Tareas", "autor": "Gabriel"}
