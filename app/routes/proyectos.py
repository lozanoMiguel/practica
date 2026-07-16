from fastapi import HTTPException, APIRouter
from app.models.proyecto import Proyecto, ProyectoCreate, ProyectoUpdate
from app.models.tarea import Tarea
from app.db.database import contador_proyectos, proyectos_db, tareas_db
from typing import Optional, List
from datetime import datetime

router = APIRouter()
#traemos todos los proyectos. primero verificamos si hay proyectos, luego si filtros de estado y responsable y los devolvemos
@router.get("/", response_model=List[Proyecto])
def obtener_proyectos(estado: Optional[str] = None, responsable: Optional[str] = None):
    resultado = proyectos_db.copy()
    if not resultado:
        raise HTTPException(404, "No se han encontrado proyectos")
    
    if estado:
        resultado = [p for p in resultado if p.estado == estado]
        
    if responsable:
        resultado = [p for p in resultado if p.responsable == responsable]
    #añado las tareas pertenecientes a cada proyecto 
    for p in resultado:
        tareas_resultado = [t for t in tareas_db if p.id == t.proyecto_id]
        p.lista_tareas = tareas_resultado
        
    return resultado

#añadimos un proyecto nuevo a la bdd de proyectos(lista global)
@router.post("/", response_model=Proyecto, status_code=201)
def crear_proyecto(proyecto_nuevo: ProyectoCreate):
    global contador_proyectos
    global proyectos_db
    proyecto = Proyecto(**proyecto_nuevo.model_dump(), id=contador_proyectos, fecha_creacion=datetime.now().isoformat())
    contador_proyectos += 1
    proyectos_db.append(proyecto)
    return proyecto

#obtener un proyecto en particular con sus respectivas tareas
@router.get("/{proyecto_id}/tareas", response_model=dict)
def obtener_proyecto(proyecto_id: int):
    proyecto = next((p for p in proyectos_db if p.id == proyecto_id), None)
    if proyecto is None:
        raise HTTPException(404, "El proyecto no existe")
    tareas_proyecto = [t for t in tareas_db if t.proyecto_id == proyecto_id]
    tareas_completadas = [t for t in tareas_proyecto if t.completada]
    return {
    **proyecto.model_dump(),
    "cantidad_tareas": len(tareas_proyecto),
    "tareas_completadas": len(tareas_completadas),
    "lista_tareas": tareas_proyecto
}

@router.delete("/{proyecto_id}", status_code=204)
def eliminar_proyecto(id_proyecto:int):
    proyecto = next((p for p in proyectos_db if p.id == id_proyecto), None)
    if proyecto is None:
        raise HTTPException(404, "El proyecto no existe")
    #borrar las tareas anidadas a ese proyecto
    for t in tareas_db:
        if t.proyecto_id == id_proyecto:
            tareas_db.remove(t)

    proyectos_db.remove(proyecto)
    return

@router.put("/{proyecto_id}", response_model=Proyecto)
def actualizar_proyecto(proyecto_id: int, proyecto: ProyectoUpdate):
    for i,p in enumerate(proyectos_db):
        if p.id == proyecto_id:
            cambios_dic = proyecto.model_dump(exclude_unset=True)
            proyecto_actualizado = p.model_copy(update=cambios_dic)
            proyectos_db[i] = proyecto_actualizado
            return proyecto_actualizado
    raise HTTPException(404, "El proyecto no existe")

@router.get("/responsable/{nombre}", response_model=List[Proyecto])
def obtener_proyectos_responsable(nombre: str):
    responsable = next((n for n in proyectos_db if n.responsable == nombre), None)
    if responsable is None:
        raise HTTPException(404, "Esta persona no tiene proyectos a cargo")
    
    resultado = [p for p in proyectos_db if p.responsable == nombre]
    
    return resultado
  
 #obtenemos todas las tareas de un proyecto mediante el id del proyecto, si no existe lanzamos un error, si existe devolvemos una lista de objetos de la clase Tarea
@router.get("/{proyecto_id}/tareas", response_model=List[Tarea])
#añadi literal from typing y field from pydantic para verificar que los campos que se pasan sean valiods en swagger ui
def obtener_tareas(proyecto_id: int, prioridad: Optional[str] = None, completado: Optional[bool] = None):
    proyecto = next((p for p in proyectos_db if p.id == proyecto_id), None)
    if proyecto is None:
        raise HTTPException(404, "Proyecto no encontrado")
    
    resultado = [t for t in tareas_db if t.proyecto_id == proyecto_id]
    
    if prioridad:
        resultado = [t for t in tareas_db if t.prioridad == prioridad]
        
    if completado is not None:
        resultado = [t for t in tareas_db if t.completada == completado]
    
    if not resultado:
        raise HTTPException(404, "El proyecto no contiene tareas")
    
    return resultado   
    
  