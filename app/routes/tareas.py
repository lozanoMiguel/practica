from fastapi import HTTPException, APIRouter
from app.models.tarea import Tarea, TareaCreate, TareaUpdate
from app.db.database import contador_tareas, tareas_db, proyectos_db
from typing import Optional, List
from datetime import datetime

router = APIRouter()
#añadimos una nueva tarea. primero chequeamos el proyecto exista, de ser asi, lo añadimos
@router.post("/{proyecto_id}/tareas", response_model=Tarea)
def crear_tarea(tarea_nueva: TareaCreate, proyecto_id:int):
    global contador_tareas
    global tareas_db
    proyecto = next((p for p in proyectos_db if p.id == proyecto_id),None)
    if proyecto is None:
        raise HTTPException(404, "Proyecto no encontrado")
    
    tarea = Tarea(**tarea_nueva.model_dump(), id=contador_tareas, proyecto_id=proyecto_id)
    
    contador_tareas += 1
    tareas_db.append(tarea)
    
    return tarea