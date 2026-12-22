# Imagen base: Python 3.13 en una versión ligera ("slim") de Debian Linux.
FROM python:3.13-slim

# No generar archivos .pyc y mostrar los logs al momento.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Carpeta de trabajo dentro del contenedor.
WORKDIR /app

# Primero solo las dependencias: Docker guarda esta capa en caché y no
# vuelve a instalar nada mientras requirements.txt no cambie.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Después el código de la API y las migraciones.
COPY alembic.ini ./
COPY migrations ./migrations
COPY app ./app

# Ejecutar como un usuario sin privilegios (no como root), por seguridad.
# /app/data es donde vivirá la base de datos (montada como volumen).
RUN useradd --create-home appuser \
    && mkdir /app/data \
    && chown appuser /app/data
USER appuser

ENV DATABASE_URL=sqlite:////app/data/tareas.db

EXPOSE 8000

# Al arrancar: primero aplica las migraciones pendientes y después inicia la API.
# "fastapi run" es el modo producción: sin recarga automática y escuchando
# en todas las interfaces (0.0.0.0) para que se pueda acceder desde fuera.
CMD ["sh", "-c", "alembic upgrade head && fastapi run app/main.py --port 8000"]
