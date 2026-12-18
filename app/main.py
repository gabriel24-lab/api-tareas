from fastapi import FastAPI

app = FastAPI(title="API de Tareas", version="0.1.0")


@app.get("/")
def inicio():
    return {"mensaje": "API de tareas funcionando"}


@app.get("/Info")
def info():
    return {"nombre": "Api de tareas", "autor": "Gabriel"}
