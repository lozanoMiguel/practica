from fastapi import HTTPException, APIRouter
from pydantic import Field
from app.models.tarea import Tarea, TareaCreate, TareaUpdate
from app.db.database import contador_tareas, tareas_db, proyectos_db
from typing import Optional, List


router = APIRouter()

@router.get("/", response_model=List[Tarea])
def obtener_todas_las_tareas(prioridad: Optional[str] = None, completado: Optional[bool] = None):
    resultado = tareas_db.copy()
    
    if prioridad:
        resultado = [t for t in resultado if t.prioridad == prioridad]
        
    if completado is not None:
        resultado = [t for t in resultado if t.completada == completado]
        
    if not resultado:
        raise HTTPException(404, "No hay tareas")
        
    return resultado

#añadimos una nueva tarea. primero chequeamos el proyecto exista, de ser asi, lo añadimos
@router.post("/{proyecto_id}/tareas", response_model=Tarea)
def crear_tarea(proyecto_id:int, tarea_nueva: TareaCreate):
    global contador_tareas
    global tareas_db
    proyecto = next((p for p in proyectos_db if p.id == proyecto_id),None)
    if proyecto is None:
        raise HTTPException(404, "Proyecto no encontrado")
    
    tarea = Tarea(**tarea_nueva.model_dump(), id=contador_tareas, proyecto_id=proyecto_id)
    
    contador_tareas += 1
    tareas_db.append(tarea)
    
    return tarea

#obtenemos una tarea en especifico, chequeamos que le proyecto exista, de ser asi, buscamos la tarea por id pasado por parametro y que tambien coincida con el id del proyecto
@router.get("/{proyecto_id}/tareas/{tarea_id}", response_model=Tarea)
def obtener_tarea(proyecto_id: int, tarea_id: int):
    proyecto = next((p for p in proyectos_db if p.id == proyecto_id),None)
    if proyecto is None:
        raise HTTPException(404, "Proyecto no encontrado")
    tarea = next((t for t in tareas_db if t.id == tarea_id and t.proyecto_id == proyecto_id), None)
    if tarea is None:
        raise HTTPException(404, "La taera no existe")
    return tarea

@router.delete("/{proyecto_id}/tareas/{tarea_id}", status_code=204)
def eliminar_tarea(proyecto_id: int, tarea_id: int):
    tarea = next((t for t in tareas_db if t.proyecto_id == proyecto_id and t.id == tarea_id),None)
    if tarea is None:
        raise HTTPException(404, "La tarea no existe")  
    tareas_db.remove(tarea)
    return

@router.put("/{proyecto_id}/tareas/{tarea_id}", response_model=Tarea)
def actualizar_tarea(proyecto_id: int, tarea_id: int, tarea: TareaUpdate):
    for i,t in enumerate(tareas_db):
        if t.proyecto_id == proyecto_id and t.id == tarea_id:
            cambios = tarea.model_dump(exclude_unset=True)
            tarea_actualizada = t.model_copy(update=cambios)
            tareas_db[i]=tarea_actualizada
            return tarea_actualizada
    raise HTTPException(404, "La tarea no existe")




    


    