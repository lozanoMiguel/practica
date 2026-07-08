from typing import List
from app.models.proyecto import Proyecto
from app.models.tarea import Tarea

proyectos_db: List[Proyecto] = []
tareas_db: List[Tarea] = []
contador_proyectos = 1
contador_tareas = 1