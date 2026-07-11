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
    if resultado is None:
        raise HTTPException(404, "No se han encontrado proyectos")
    
    if estado:
        resultado = [p for p in resultado if p.estado == estado]
        
    if responsable:
        resultado = [p for p in resultado if p.responsable == responsable]
    #añado las tareas pertenecientes a cada proyecto 
    for p in resultado:
        for t in tareas_db:
            if p.id == t.proyecto_id:
                p.lista_tareas.append(t)
        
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
    #este bloque es para imprimir el diccionario en un orden determinado
    proyecto.lista_tareas = tareas_proyecto
    items = list(proyecto.model_dump().items())
    items.insert(6, ("cantidad de tareas", len(tareas_proyecto)))
    items.insert(7, ("tareas completadas", len(tareas_completadas)))
    #fin del bloque
    return dict(items)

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
    
    
    