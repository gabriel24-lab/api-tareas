"""Conexión con la base de datos SQLite."""

import os
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# La base de datos es un archivo (tareas.db) en la carpeta desde la que se
# arranca la API. Se puede cambiar con la variable de entorno DATABASE_URL.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tareas.db")

# check_same_thread=False: FastAPI puede atender peticiones en hilos distintos,
# y SQLite por defecto solo deja usar la conexión al hilo que la creó.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Clase base de la que heredan todas las tablas."""


def get_session() -> Iterator[Session]:
    """Abre una sesión por petición y la cierra al terminar.

    FastAPI la usa como dependencia: cada ruta que la pide recibe su propia sesión.
    """
    with SessionLocal() as session:
        yield session
