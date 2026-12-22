"""Punto de entrada de la API: crea la aplicación y registra las rutas.

Las tablas ya no se crean aquí: las crea Alembic con `alembic upgrade head`.
"""

from fastapi import FastAPI

from app.routers import tareas

app = FastAPI(
    title="API de Tareas",
    version="0.1.0",
    description="API para crear, consultar, actualizar y eliminar tareas.",
)

app.include_router(tareas.router)


@app.get("/", tags=["General"])
def inicio():
    return {"mensaje": "API de tareas funcionando"}


@app.get("/info", tags=["General"])
def info():
    return {"nombre": "API de Tareas", "autor": "Gabriel"}
