from fastapi import FastAPI
from app.routes import proyectos, tareas

app = FastAPI(title="API de Proyectos", version="1.0.0")

app.include_router(proyectos.router, prefix="/proyectos", tags=["Proyectos"])
app.include_router(tareas.router, prefix="/tareas", tags=["Tareas"])

@app.get("/")
def root():
    return {"message": "API de Proyectos funcionando"}