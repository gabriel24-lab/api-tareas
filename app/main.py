"""Punto de entrada de la API: crea la aplicación y registra las rutas.

Las tablas no se crean aquí: las crea Alembic con `alembic upgrade head`.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import ORIGENES_PERMITIDOS
from app.routers import tareas, usuarios

app = FastAPI(
    title="API de Tareas",
    version="0.2.0",
    description=(
        "API para gestionar tareas. Regístrate en `POST /usuarios`, "
        "pulsa **Authorize** e inicia sesión con tu email y contraseña."
    ),
)

# CORS: el navegador solo deja que una web (p. ej. localhost:4200) llame a otra
# dirección (esta API, localhost:8000) si la API lo autoriza con estas cabeceras.
app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGENES_PERMITIDOS,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(usuarios.router)
app.include_router(tareas.router)


@app.get("/", tags=["General"])
def inicio():
    return {"mensaje": "API de tareas funcionando"}


@app.get("/info", tags=["General"])
def info():
    return {"nombre": "API de Tareas", "autor": "Gabriel"}
