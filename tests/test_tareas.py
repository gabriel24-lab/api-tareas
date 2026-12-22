"""Pruebas de las rutas de /tareas.

Cada prueba sigue el patrón: preparar datos -> hacer la petición -> comprobar.
"""

from datetime import UTC, datetime, timedelta


def crear(client, titulo="Comprar pan", descripcion=None):
    """Ayudante: crea una tarea y devuelve su JSON."""
    respuesta = client.post("/tareas", json={"titulo": titulo, "descripcion": descripcion})
    assert respuesta.status_code == 201
    return respuesta.json()


# --- General -----------------------------------------------------------------


def test_inicio_responde(client):
    respuesta = client.get("/")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"mensaje": "API de tareas funcionando"}


# --- Crear -------------------------------------------------------------------


def test_crear_tarea_devuelve_201_y_valores_por_defecto(client):
    respuesta = client.post("/tareas", json={"titulo": "Comprar pan", "descripcion": "Integral"})

    assert respuesta.status_code == 201
    datos = respuesta.json()
    assert datos["id"] == 1
    assert datos["titulo"] == "Comprar pan"
    assert datos["descripcion"] == "Integral"
    assert datos["completada"] is False
    assert "fecha_creacion" in datos


def test_fecha_de_creacion_en_utc(client):
    tarea = crear(client)

    # El "Z" final indica UTC; fromisoformat lo convierte a una fecha con zona.
    assert tarea["fecha_creacion"].endswith("Z")
    fecha = datetime.fromisoformat(tarea["fecha_creacion"])
    assert abs(datetime.now(UTC) - fecha) < timedelta(minutes=1)


def test_crear_tarea_sin_descripcion(client):
    respuesta = client.post("/tareas", json={"titulo": "Solo título"})
    assert respuesta.status_code == 201
    assert respuesta.json()["descripcion"] is None


def test_crear_tarea_quita_espacios_del_titulo(client):
    tarea = crear(client, titulo="   Comprar pan   ")
    assert tarea["titulo"] == "Comprar pan"


def test_crear_tarea_sin_titulo_devuelve_422(client):
    respuesta = client.post("/tareas", json={"descripcion": "Sin título"})
    assert respuesta.status_code == 422


def test_crear_tarea_con_titulo_vacio_devuelve_422(client):
    respuesta = client.post("/tareas", json={"titulo": "   "})
    assert respuesta.status_code == 422


def test_crear_tarea_con_titulo_demasiado_largo_devuelve_422(client):
    respuesta = client.post("/tareas", json={"titulo": "x" * 101})
    assert respuesta.status_code == 422


def test_crear_tarea_con_campo_desconocido_devuelve_422(client):
    respuesta = client.post("/tareas", json={"titulo": "Pan", "prioridad": 1})
    assert respuesta.status_code == 422


def test_el_cliente_no_puede_elegir_el_id(client):
    respuesta = client.post("/tareas", json={"titulo": "Pan", "id": 99})
    assert respuesta.status_code == 422


# --- Listar y consultar ------------------------------------------------------


def test_listar_tareas_vacio(client):
    respuesta = client.get("/tareas")
    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_listar_tareas_devuelve_todas_en_orden(client):
    crear(client, titulo="Primera")
    crear(client, titulo="Segunda")

    titulos = [tarea["titulo"] for tarea in client.get("/tareas").json()]
    assert titulos == ["Primera", "Segunda"]


def test_listar_tareas_filtra_por_estado(client):
    pendiente = crear(client, titulo="Pendiente")
    hecha = crear(client, titulo="Hecha")
    client.patch(f"/tareas/{hecha['id']}/estado", json={"completada": True})

    completadas = client.get("/tareas", params={"completada": True}).json()
    pendientes = client.get("/tareas", params={"completada": False}).json()

    assert [t["id"] for t in completadas] == [hecha["id"]]
    assert [t["id"] for t in pendientes] == [pendiente["id"]]


def test_obtener_tarea_por_id(client):
    tarea = crear(client)
    respuesta = client.get(f"/tareas/{tarea['id']}")
    assert respuesta.status_code == 200
    assert respuesta.json() == tarea


def test_obtener_tarea_inexistente_devuelve_404(client):
    respuesta = client.get("/tareas/999")
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "No existe ninguna tarea con id 999"}


def test_id_que_no_es_numero_devuelve_422(client):
    respuesta = client.get("/tareas/abc")
    assert respuesta.status_code == 422


# --- Actualizar --------------------------------------------------------------


def test_actualizar_tarea(client):
    tarea = crear(client, titulo="Viejo", descripcion="Antes")

    respuesta = client.put(
        f"/tareas/{tarea['id']}", json={"titulo": "Nuevo", "descripcion": "Después"}
    )

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["titulo"] == "Nuevo"
    assert datos["descripcion"] == "Después"
    # Lo que no se envía en el PUT no cambia:
    assert datos["completada"] is False
    assert datos["fecha_creacion"] == tarea["fecha_creacion"]


def test_actualizar_tarea_inexistente_devuelve_404(client):
    respuesta = client.put("/tareas/999", json={"titulo": "Nuevo"})
    assert respuesta.status_code == 404


def test_actualizar_con_titulo_vacio_devuelve_422(client):
    tarea = crear(client)
    respuesta = client.put(f"/tareas/{tarea['id']}", json={"titulo": ""})
    assert respuesta.status_code == 422


# --- Cambiar estado ----------------------------------------------------------


def test_marcar_como_completada_y_volver_a_pendiente(client):
    tarea = crear(client)
    url = f"/tareas/{tarea['id']}/estado"

    completada = client.patch(url, json={"completada": True})
    assert completada.status_code == 200
    assert completada.json()["completada"] is True

    pendiente = client.patch(url, json={"completada": False})
    assert pendiente.json()["completada"] is False


def test_cambiar_estado_con_valor_no_booleano_devuelve_422(client):
    tarea = crear(client)
    respuesta = client.patch(f"/tareas/{tarea['id']}/estado", json={"completada": "quizás"})
    assert respuesta.status_code == 422


def test_cambiar_estado_de_tarea_inexistente_devuelve_404(client):
    respuesta = client.patch("/tareas/999/estado", json={"completada": True})
    assert respuesta.status_code == 404


# --- Eliminar ----------------------------------------------------------------


def test_eliminar_tarea(client):
    tarea = crear(client)

    respuesta = client.delete(f"/tareas/{tarea['id']}")

    assert respuesta.status_code == 204
    assert client.get(f"/tareas/{tarea['id']}").status_code == 404


def test_eliminar_tarea_inexistente_devuelve_404(client):
    respuesta = client.delete("/tareas/999")
    assert respuesta.status_code == 404


def test_no_se_reutiliza_el_id_de_una_tarea_borrada(client):
    primera = crear(client)
    client.delete(f"/tareas/{primera['id']}")

    segunda = crear(client)

    assert segunda["id"] != primera["id"]
