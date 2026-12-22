"""Pruebas de CORS: qué webs pueden llamar a la API desde el navegador."""

ORIGEN_ANGULAR = "http://localhost:4200"


def test_preflight_desde_la_web_de_angular_esta_permitido(cliente_anonimo):
    # Antes de un POST con JSON, el navegador pregunta con OPTIONS si puede hacerlo.
    respuesta = cliente_anonimo.options(
        "/tareas",
        headers={
            "Origin": ORIGEN_ANGULAR,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )

    assert respuesta.status_code == 200
    assert respuesta.headers["access-control-allow-origin"] == ORIGEN_ANGULAR


def test_respuesta_normal_incluye_la_cabecera_cors(cliente_anonimo):
    respuesta = cliente_anonimo.get("/", headers={"Origin": ORIGEN_ANGULAR})
    assert respuesta.headers["access-control-allow-origin"] == ORIGEN_ANGULAR


def test_origen_desconocido_no_recibe_permiso(cliente_anonimo):
    respuesta = cliente_anonimo.get("/", headers={"Origin": "https://web-maliciosa.example"})
    assert "access-control-allow-origin" not in respuesta.headers
