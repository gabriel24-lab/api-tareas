"""Configuración compartida de las pruebas.

Cada prueba usa una base de datos SQLite en memoria, nueva y vacía,
así las pruebas no tocan tu tareas.db ni dependen unas de otras.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_session
from app.main import app


@pytest.fixture
def client():
    # StaticPool: todas las sesiones comparten la misma conexión,
    # necesario para que la base de datos en memoria no desaparezca.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    SesionPrueba = sessionmaker(bind=engine)

    def get_session_prueba():
        with SesionPrueba() as session:
            yield session

    # Sustituye la sesión real por la de prueba en todas las rutas.
    app.dependency_overrides[get_session] = get_session_prueba
    yield TestClient(app)
    app.dependency_overrides.clear()
