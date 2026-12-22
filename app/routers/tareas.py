"""Rutas de /tareas. Por ahora los datos se guardan en memoria."""

from datetime import datetime
from itertools import count

from fastapi import APIRouter, HTTPException, status

from app.schemas import Tarea, TareaActualizar, TareaCrear, TareaEstado

router = APIRouter(prefix="/tareas", tags=["Tareas"])

# "Base de datos" en memoria: {id: tarea}. Se pierde al reiniciar el servidor.
_tareas: dict[int, Tarea] = {}
_contador_id = count(1)


def _buscar_tarea(tarea_id: int) -> Tarea:
    """Devuelve la tarea o responde 404 si no existe."""
    tarea = _tareas.get(tarea_id)
    if tarea is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe ninguna tarea con id {tarea_id}",
        )
    return tarea


@router.post("", status_code=status.HTTP_201_CREATED)
def crear_tarea(datos: TareaCrear) -> Tarea:
    tarea = Tarea(
        id=next(_contador_id),
        completada=False,
        fecha_creacion=datetime.now(),
        **datos.model_dump(),
    )
    _tareas[tarea.id] = tarea
    return tarea


@router.get("")
def listar_tareas(completada: bool | None = None) -> list[Tarea]:
    """Lista las tareas. Con ?completada=true o ?completada=false las filtra."""
    tareas = list(_tareas.values())
    if completada is not None:
        tareas = [tarea for tarea in tareas if tarea.completada == completada]
    return tareas


@router.get("/{tarea_id}")
def obtener_tarea(tarea_id: int) -> Tarea:
    return _buscar_tarea(tarea_id)


@router.put("/{tarea_id}")
def actualizar_tarea(tarea_id: int, datos: TareaActualizar) -> Tarea:
    tarea = _buscar_tarea(tarea_id)
    tarea_actualizada = tarea.model_copy(update=datos.model_dump())
    _tareas[tarea_id] = tarea_actualizada
    return tarea_actualizada


@router.patch("/{tarea_id}/estado")
def cambiar_estado(tarea_id: int, datos: TareaEstado) -> Tarea:
    tarea = _buscar_tarea(tarea_id)
    tarea_actualizada = tarea.model_copy(update={"completada": datos.completada})
    _tareas[tarea_id] = tarea_actualizada
    return tarea_actualizada


@router.delete("/{tarea_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_tarea(tarea_id: int) -> None:
    _buscar_tarea(tarea_id)
    del _tareas[tarea_id]
