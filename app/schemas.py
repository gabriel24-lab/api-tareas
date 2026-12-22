"""Esquemas de Pydantic: la forma de los datos que entran y salen de la API.

FastAPI usa estas clases para validar el JSON que recibe y para generar
la documentación de /docs.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TareaEntrada(BaseModel):
    """Campos que el cliente puede enviar para crear o editar una tarea."""

    # str_strip_whitespace: quita los espacios al principio y al final,
    #   así un título como "   " queda vacío y no pasa la validación.
    # extra="forbid": si el cliente envía un campo que no existe
    #   (por ejemplo "titlo" mal escrito), responde con un error claro.
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    titulo: str = Field(min_length=1, max_length=100, examples=["Comprar pan"])
    descripcion: str | None = Field(default=None, max_length=500, examples=["Integral"])


class TareaCrear(TareaEntrada):
    """Datos para crear una tarea (POST /tareas)."""


class TareaActualizar(TareaEntrada):
    """Datos para reemplazar el título y la descripción (PUT /tareas/{id})."""


class TareaEstado(BaseModel):
    """Datos para marcar una tarea como completada o pendiente."""

    model_config = ConfigDict(extra="forbid")

    completada: bool


class Tarea(BaseModel):
    """Una tarea tal como la devuelve la API."""

    # Permite crear este esquema a partir de un objeto de SQLAlchemy (TareaDB).
    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str | None
    completada: bool
    fecha_creacion: datetime
