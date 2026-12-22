"""Punto de entrada de la API: crea la aplicación y registra las rutas."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app.routers import tareas


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Se ejecuta al arrancar: crea las tablas si todavía no existen."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="API de Tareas",
    version="0.1.0",
    description="API para crear, consultar, actualizar y eliminar tareas.",
    lifespan=lifespan,
)

app.include_router(tareas.router)


@app.get("/", tags=["General"])
def inicio():
    return {"mensaje": "API de tareas funcionando"}


@app.get("/info", tags=["General"])
def info():
    return {"nombre": "API de Tareas", "autor": "Gabriel"}
