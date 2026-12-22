"""Conexión con la base de datos SQLite."""

import os
from collections.abc import Iterator
from datetime import UTC, datetime

from sqlalchemy import DateTime, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.types import TypeDecorator

# La base de datos es un archivo (tareas.db) en la carpeta desde la que se
# arranca la API. Se puede cambiar con la variable de entorno DATABASE_URL.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tareas.db")

# check_same_thread=False: FastAPI puede atender peticiones en hilos distintos,
# y SQLite por defecto solo deja usar la conexión al hilo que la creó.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Clase base de la que heredan todas las tablas."""


def ahora_utc() -> datetime:
    """Fecha y hora actuales en UTC, sin depender de la zona horaria del equipo."""
    return datetime.now(UTC)


class FechaUTC(TypeDecorator[datetime]):
    """Columna de fecha que siempre guarda y devuelve la hora en UTC.

    SQLite no guarda la zona horaria. Sin este tipo, las fechas volverían
    "sin zona" y no se sabría si son la hora de tu PC, la de Docker o UTC.
    """

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect) -> datetime | None:
        """Al guardar: convierte a UTC y quita la zona (SQLite no la admite)."""
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("La fecha debe indicar su zona horaria")
        return value.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, value: datetime | None, dialect) -> datetime | None:
        """Al leer: vuelve a marcar la fecha como UTC."""
        if value is None:
            return None
        return value.replace(tzinfo=UTC)


def get_session() -> Iterator[Session]:
    """Abre una sesión por petición y la cierra al terminar.

    FastAPI la usa como dependencia: cada ruta que la pide recibe su propia sesión.
    """
    with SessionLocal() as session:
        yield session
