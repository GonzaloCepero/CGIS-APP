from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, Any
from datetime import datetime
import uuid

class Paciente(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    nombre: str = Field(..., min_length=1, max_length=50)
    apellido: str = Field(..., min_length=1, max_length=50)
    genero: str = Field(alias="género")
    fechaNacimiento: datetime

    @field_validator('genero')
    @classmethod
    def validar_genero(cls, v):
        valor = v.lower()
        if valor not in ['masculino', 'femenino', 'otro']:
            raise ValueError('El género debe ser masculino, femenino u otro')
        return valor

class TensionValores(BaseModel):
    sistolica: int = Field(..., gt=0, lt=300, description="Tensión sistólica")
    diastolica: int = Field(..., gt=0, lt=200, description="Tensión diastólica")
    metodo: Optional[str] = "Oscillometry"
    sitio: Optional[str] = "Wrist Right"
    brazalete: Optional[str] = "Adult standard"
    dispositivo: Optional[str] = "Home oscillometric device"

class Tension(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    id_paciente: str
    valores: TensionValores
    estado: Optional[str] = "final"
    fecha: datetime
    valoracion: Optional[str] = "Normal"
    valor_en_rango: Optional[bool] = True
