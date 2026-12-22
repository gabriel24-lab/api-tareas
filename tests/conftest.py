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

PASSWORD = "contraseña-de-prueba"


@pytest.fixture
def base_de_datos_de_prueba():
    """Sustituye la base de datos real por una en memoria durante la prueba."""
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

    app.dependency_overrides[get_session] = get_session_prueba
    yield
    app.dependency_overrides.clear()


def registrar_e_iniciar_sesion(cliente: TestClient, email: str) -> None:
    """Registra un usuario y deja su token puesto en el cliente."""
    respuesta = cliente.post("/usuarios", json={"email": email, "password": PASSWORD})
    assert respuesta.status_code == 201
    respuesta = cliente.post("/auth/token", data={"username": email, "password": PASSWORD})
    assert respuesta.status_code == 200
    cliente.headers["Authorization"] = f"Bearer {respuesta.json()['access_token']}"


@pytest.fixture
def cliente_anonimo(base_de_datos_de_prueba):
    """Cliente sin iniciar sesión."""
    return TestClient(app)


@pytest.fixture
def client(base_de_datos_de_prueba):
    """Cliente con la sesión iniciada como ana@example.com."""
    cliente = TestClient(app)
    registrar_e_iniciar_sesion(cliente, "ana@example.com")
    return cliente


@pytest.fixture
def otro_cliente(base_de_datos_de_prueba):
    """Cliente con la sesión iniciada como otro usuario (beto@example.com)."""
    cliente = TestClient(app)
    registrar_e_iniciar_sesion(cliente, "beto@example.com")
    return cliente
