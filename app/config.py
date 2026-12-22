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
