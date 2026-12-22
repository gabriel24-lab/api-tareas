"""Tablas de la base de datos (modelos de SQLAlchemy)."""

from datetime import datetime

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base, FechaUTC, ahora_utc


class TareaDB(Base):
    """Tabla "tareas": cada instancia es una fila."""

    __tablename__ = "tareas"
    # Sin esto, SQLite puede reutilizar el id de una tarea borrada.
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(100))
    descripcion: Mapped[str | None] = mapped_column(String(500))
    completada: Mapped[bool] = mapped_column(default=False)
    fecha_creacion: Mapped[datetime] = mapped_column(FechaUTC, default=ahora_utc)
