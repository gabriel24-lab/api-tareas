"""Configuración que cambia según dónde se ejecute la API.

Los valores se leen de variables de entorno. Los que hay por defecto
solo sirven para desarrollo en tu PC.
"""

import os

# Clave para firmar los tokens. Quien la conozca puede fabricar tokens válidos:
# en producción debe ser larga, aleatoria y secreta (nunca subirla a Git).
SECRET_KEY = os.getenv("SECRET_KEY", "solo-para-desarrollo-no-usar-en-produccion")

ALGORITMO_JWT = "HS256"

MINUTOS_VALIDEZ_TOKEN = int(os.getenv("MINUTOS_VALIDEZ_TOKEN", "30"))

# Webs (orígenes) que pueden llamar a la API desde el navegador (CORS).
# Separadas por comas. Por defecto, la web de Angular en desarrollo.
ORIGENES_PERMITIDOS = [
    origen.strip()
    for origen in os.getenv(
        "ORIGENES_PERMITIDOS", "http://localhost:4200,http://127.0.0.1:4200"
    ).split(",")
    if origen.strip()
]
