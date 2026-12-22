"""Rutas de /tareas. Los datos se guardan en SQLite."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import TareaDB
from app.schemas import Tarea, TareaActualizar, TareaCrear, TareaEstado

router = APIRouter(prefix="/tareas", tags=["Tareas"])

# Atajo: cualquier ruta con un parámetro de este tipo recibe una sesión abierta.
SesionDB = Annotated[Session, Depends(get_session)]


def _buscar_tarea(sesion: Session, tarea_id: int) -> TareaDB:
    """Devuelve la tarea o responde 404 si no existe."""
    tarea = sesion.get(TareaDB, tarea_id)
    if tarea is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe ninguna tarea con id {tarea_id}",
        )
    return tarea


@router.post("", response_model=Tarea, status_code=status.HTTP_201_CREATED)
def crear_tarea(datos: TareaCrear, sesion: SesionDB):
    tarea = TareaDB(**datos.model_dump())
    sesion.add(tarea)
    sesion.commit()
    sesion.refresh(tarea)  # recarga id y fecha_creacion, que pone la base de datos
    return tarea


@router.get("", response_model=list[Tarea])
def listar_tareas(
    sesion: SesionDB,
    completada: Annotated[
        bool | None, Query(description="true = solo completadas, false = solo pendientes")
    ] = None,
    buscar: Annotated[
        str | None,
        Query(min_length=1, max_length=100, description="Texto a buscar en título o descripción"),
    ] = None,
    limit: Annotated[int, Query(ge=1, le=100, description="Cuántas tareas devolver")] = 20,
    offset: Annotated[int, Query(ge=0, description="Cuántas tareas saltar")] = 0,
):
    """Lista las tareas, con filtros opcionales y paginación.

    Ejemplo: /tareas?buscar=pan&completada=false&limit=10&offset=20
    devuelve las tareas pendientes que contienen "pan", de la 21 a la 30.
    """
    consulta = select(TareaDB)
    if completada is not None:
        consulta = consulta.where(TareaDB.completada == completada)
    if buscar is not None:
        patron = f"%{buscar}%"
        consulta = consulta.where(
            or_(TareaDB.titulo.ilike(patron), TareaDB.descripcion.ilike(patron))
        )
    consulta = consulta.order_by(TareaDB.id).limit(limit).offset(offset)
    return sesion.scalars(consulta).all()


@router.get("/{tarea_id}", response_model=Tarea)
def obtener_tarea(tarea_id: int, sesion: SesionDB):
    return _buscar_tarea(sesion, tarea_id)


@router.put("/{tarea_id}", response_model=Tarea)
def actualizar_tarea(tarea_id: int, datos: TareaActualizar, sesion: SesionDB):
    tarea = _buscar_tarea(sesion, tarea_id)
    tarea.titulo = datos.titulo
    tarea.descripcion = datos.descripcion
    sesion.commit()
    sesion.refresh(tarea)
    return tarea


@router.patch("/{tarea_id}/estado", response_model=Tarea)
def cambiar_estado(tarea_id: int, datos: TareaEstado, sesion: SesionDB):
    tarea = _buscar_tarea(sesion, tarea_id)
    tarea.completada = datos.completada
    sesion.commit()
    sesion.refresh(tarea)
    return tarea


@router.delete("/{tarea_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_tarea(tarea_id: int, sesion: SesionDB) -> None:
    tarea = _buscar_tarea(sesion, tarea_id)
    sesion.delete(tarea)
    sesion.commit()
