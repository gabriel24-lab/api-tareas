from datetime import datetime
from itertools import count

from fastapi import FastAPI

from app.schemas import Tarea, TareaCrear
app = FastAPI(title="API de Tareas", version="0.1.0")
tareas: list[Tarea] = []
contador_id = count(1)

@app.get("/")
def inicio():
    return {"mensaje": "API de tareas funcionando"}


@app.get("/info")
def info():
    return {"nombre": "Api de tareas", "autor": "Gabriel"}

@app.post("/tareas", status_code=201)
def crear_tarea(datos: TareaCrear) -> Tarea:
    tarea = Tarea(
        id=next(contador_id),
        fecha_creacion=datetime.now(),
        **datos.model_dump(),
    )
    tareas.append(tarea)
    return tarea
