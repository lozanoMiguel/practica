from fastapi import HTTPException, APIRouter
from pydantic import Field
from app.models.tarea import Tarea, TareaCreate, TareaUpdate
from app.db.database import contador_tareas, tareas_db, proyectos_db
from typing import Optional, List, Literal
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
#obtenemos todas las tareas de un proyecto mediante el id del proyecto, si no existe lanzamos un error, si existe devolvemos una lista de objetos de la clase Tarea
@router.get("/proyectos/{proyecto_id}/tareas", response_model=List[Tarea])
#añadi literal from typing y field from pydantic para verificar que los campos que se pasan sean valiods en swagger ui
def obtener_tareas(proyecto_id: int, prioridad: Optional[str] = None, completado: Optional[bool] = None, ):
    proyecto = next((p for p in proyectos_db if p.id == proyecto_id), None)
    if proyecto is None:
        raise HTTPException(404, "Proyecto no encontrado")
    
    resultado = [t for t in tareas_db if t.proyecto_id == proyecto_id]
    
    if prioridad:
        resultado = [t for t in tareas_db if t.prioridad == prioridad]
        
    if completado is not None:
        resultado = [t for t in tareas_db if t.completada == completado]
    
    if resultado is None:
        raise HTTPException(404, "El proyecto no contiene tareas")
    
    return resultado
#obtenemos una tarea en especifico, chequeamos que le proyecto exista, de ser asi, buscamos la tarea por id pasado por parametro y que tambien coincida con el id del proyecto
@router.get("/proyectos/{proyecto_id}/taeras/{tarea_id}", response_model=Tarea)
def obtener_tarea(proyecto_id: int, tarea_id: int):
    proyecto = next((p for p in proyectos_db if p.id == proyecto_id),None)
    if proyecto is None:
        raise HTTPException(404, "Proyecto no encontrado")
    tarea = next((t for t in tareas_db if t.id == tarea_id and t.proyecto_id == proyecto_id), None)
    if tarea is None:
        raise HTTPException(404, "La taera no existe")
    return tarea

@router.delete("/proyectos/{proyecto_id}/tareas/{tarea_id}", status_code=204)
def eliminar_tarea(proyecto_id: int, tarea_id: int):
    proyecto = next((p for p in proyectos_db if p.id == proyecto_id), None)
    if proyecto is None:
        raise HTTPException(404, "El proyecto no existe")
    tarea = next((t for t in tareas_db if t.id == tarea_id and t.proyecto_id == proyecto_id), None)
    if tarea is None:
        raise HTTPException(404, "La taera no existe")
    tareas_db.remove(tarea)
    return
    