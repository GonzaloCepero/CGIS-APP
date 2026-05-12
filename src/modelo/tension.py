from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid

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
