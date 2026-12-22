"""Pruebas de registro, inicio de sesión y protección de las rutas."""

from app.seguridad import crear_token
from tests.conftest import PASSWORD

# --- Registro ----------------------------------------------------------------


def test_registrar_usuario(cliente_anonimo):
    respuesta = cliente_anonimo.post(
        "/usuarios", json={"email": "Ana@Example.com", "password": PASSWORD}
    )

    assert respuesta.status_code == 201
    datos = respuesta.json()
    assert datos["email"] == "ana@example.com"  # se guarda en minúsculas
    assert "password" not in datos
    assert "password_hash" not in datos


def test_registrar_email_repetido_devuelve_409(cliente_anonimo):
    usuario = {"email": "ana@example.com", "password": PASSWORD}
    cliente_anonimo.post("/usuarios", json=usuario)

    respuesta = cliente_anonimo.post(
        "/usuarios", json={"email": "ANA@example.com", "password": PASSWORD}
    )

    assert respuesta.status_code == 409


def test_registrar_con_email_invalido_devuelve_422(cliente_anonimo):
    respuesta = cliente_anonimo.post(
        "/usuarios", json={"email": "no-es-un-email", "password": PASSWORD}
    )
    assert respuesta.status_code == 422


def test_registrar_con_password_corta_devuelve_422(cliente_anonimo):
    respuesta = cliente_anonimo.post(
        "/usuarios", json={"email": "ana@example.com", "password": "corta"}
    )
    assert respuesta.status_code == 422


# --- Inicio de sesión --------------------------------------------------------


def test_iniciar_sesion_devuelve_token(cliente_anonimo):
    cliente_anonimo.post("/usuarios", json={"email": "ana@example.com", "password": PASSWORD})

    respuesta = cliente_anonimo.post(
        "/auth/token", data={"username": "ana@example.com", "password": PASSWORD}
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["token_type"] == "bearer"
    assert respuesta.json()["access_token"]


def test_iniciar_sesion_con_password_incorrecta_devuelve_401(cliente_anonimo):
    cliente_anonimo.post("/usuarios", json={"email": "ana@example.com", "password": PASSWORD})

    respuesta = cliente_anonimo.post(
        "/auth/token", data={"username": "ana@example.com", "password": "otra-contraseña"}
    )

    assert respuesta.status_code == 401


def test_iniciar_sesion_con_email_desconocido_devuelve_401(cliente_anonimo):
    respuesta = cliente_anonimo.post(
        "/auth/token", data={"username": "nadie@example.com", "password": PASSWORD}
    )
    assert respuesta.status_code == 401


# --- Usuario actual y tokens -------------------------------------------------


def test_obtener_mi_usuario(client):
    respuesta = client.get("/usuarios/me")
    assert respuesta.status_code == 200
    assert respuesta.json()["email"] == "ana@example.com"


def test_sin_token_devuelve_401(cliente_anonimo):
    assert cliente_anonimo.get("/usuarios/me").status_code == 401
    assert cliente_anonimo.get("/tareas").status_code == 401
    assert cliente_anonimo.post("/tareas", json={"titulo": "Pan"}).status_code == 401


def test_token_falso_devuelve_401(cliente_anonimo):
    respuesta = cliente_anonimo.get(
        "/usuarios/me", headers={"Authorization": "Bearer esto-no-es-un-token"}
    )
    assert respuesta.status_code == 401


def test_token_caducado_devuelve_401(client):
    usuario_id = client.get("/usuarios/me").json()["id"]
    token_caducado = crear_token(usuario_id, minutos_validez=-1)

    respuesta = client.get("/usuarios/me", headers={"Authorization": f"Bearer {token_caducado}"})

    assert respuesta.status_code == 401


# --- Cada usuario solo ve sus tareas -----------------------------------------


def test_un_usuario_no_ve_las_tareas_de_otro(client, otro_cliente):
    tarea_de_ana = client.post("/tareas", json={"titulo": "Tarea de Ana"}).json()
    url = f"/tareas/{tarea_de_ana['id']}"

    assert otro_cliente.get("/tareas").json() == []
    assert otro_cliente.get(url).status_code == 404
    assert otro_cliente.put(url, json={"titulo": "Hackeada"}).status_code == 404
    assert otro_cliente.patch(f"{url}/estado", json={"completada": True}).status_code == 404
    assert otro_cliente.delete(url).status_code == 404

    # La tarea de Ana sigue intacta:
    assert client.get(url).json() == tarea_de_ana
