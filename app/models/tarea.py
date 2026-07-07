from pydantic import BaseModel, Field
from typing import Optional, Literal

class TareaCreate(BaseModel):
    titulo: str = Field(..., min_length=3, max_length=100)
    descripcion: str = Field(...,min_length=5, max_length=500)
    prioridad: Literal["baja", "media", "alta"] = Field(default="media")
    completada: bool = Field(default=False)
    fecha_limite: Optional[str]

class TareaUpdate(BaseModel):
    titulo: Optional[str] = Field(..., min_length=3, max_length=100)
    descripcion: Optional[str] = Field(...,min_length=5, max_length=500)
    prioridad: Optional[Literal["baja", "media", "alta"]] = Field(default=None)
    completada: Optional[bool] = Field(default=False)
    fecha_limite: Optional[str] = None

class Tarea(TareaCreate):
    id:int
    proyecto_id:int