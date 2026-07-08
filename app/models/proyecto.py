from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from app.models.tarea import Tarea

class ProyectoCreate(BaseModel):
    nombre: str = Field(..., min_length=3, max_length=50)
    descripcion: str = Field(..., min_length=10, max_length=500)
    responsable: str = Field(..., min_length=3, max_length=50)
    estado: Literal["activo", "pausado", "finalizado"] = Field(default="activo")
    
class ProyectoUpdate(BaseModel):
    nobmre: Optional[str] = Field(None, min_length=3, max_length=50)
    descripcion: Optional[str] = Field(None, min_length=10, max_length=500)
    responsable: Optional[str] = Field(None, min_length=3, max_length=50)
    estado: Optional[Literal["activo", "pausado", "finalizado"]] = Field(default=None)
    
class Proyecto(ProyectoCreate):
    id: int
    fecha_creacion: str
    lista_tareas: Optional[List[Tarea]] = []
    
    
    
