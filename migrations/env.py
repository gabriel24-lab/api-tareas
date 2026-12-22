"""Entorno de Alembic: le dice qué base de datos usar y qué tablas esperar."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

import app.models  # noqa: F401  (registra las tablas en Base.metadata)
from app.database import DATABASE_URL, Base, FechaUTC

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Las tablas tal como están definidas en app/models.py.
# Alembic las compara con la base de datos para generar migraciones.
target_metadata = Base.metadata


def render_item(type_, obj, autogen_context):
    """Escribe FechaUTC como un DateTime normal en las migraciones.

    En la base de datos es una columna de fecha corriente; la conversión a UTC
    la hace Python. Así las migraciones no dependen del código de la app.
    """
    if type_ == "type" and isinstance(obj, FechaUTC):
        return "sa.DateTime()"
    return False


def run_migrations_offline() -> None:
    """Genera el SQL sin conectarse (alembic upgrade head --sql)."""
    context.configure(
        url=DATABASE_URL,
        target_metadata=target_metadata,
        render_item=render_item,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Se conecta a la base de datos y aplica las migraciones."""
    engine = create_engine(DATABASE_URL, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_item=render_item,
            # SQLite casi no permite ALTER TABLE: "batch" recrea la tabla por
            # debajo para poder añadir o cambiar columnas.
            render_as_batch=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
