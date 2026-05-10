from src.repositorio.database import Database
from src.esquemas.models import Tension
from pydantic import ValidationError
from datetime import datetime
import uuid

class TensionService:
    def __init__(self, db: Database):
        self.db = db

    def get_tensiones(self, filtros=None, orden_criterios=None):
        """
        Obtiene las tensiones aplicando filtros y ordenación combinables.
        filtros: dict con claves como 'id_paciente', 'sistolica_min', 'sistolica_max', 'diastolica_min', 'diastolica_max'
        orden_criterios: lista de tuplas ('campo', reverse_bool)
        """
        # Obtenemos todas o las de un paciente concreto si se pide
        paciente_id = filtros.get('id_paciente') if filtros else None
        tensiones = self.db.get_tensiones(paciente_id)

        if filtros:
            # Filtro sistolica min
            if 'sistolica_min' in filtros and filtros['sistolica_min'] is not None:
                tensiones = [t for t in tensiones if t.get("valores", {}).get("sistolica", 0) >= filtros['sistolica_min']]
            # Filtro sistolica max
            if 'sistolica_max' in filtros and filtros['sistolica_max'] is not None:
                tensiones = [t for t in tensiones if t.get("valores", {}).get("sistolica", 0) <= filtros['sistolica_max']]
            # Filtro diastolica min
            if 'diastolica_min' in filtros and filtros['diastolica_min'] is not None:
                tensiones = [t for t in tensiones if t.get("valores", {}).get("diastolica", 0) >= filtros['diastolica_min']]
            # Filtro diastolica max
            if 'diastolica_max' in filtros and filtros['diastolica_max'] is not None:
                tensiones = [t for t in tensiones if t.get("valores", {}).get("diastolica", 0) <= filtros['diastolica_max']]

        if orden_criterios:
            for campo, reverse in reversed(orden_criterios):
                if campo == 'fecha':
                    tensiones.sort(key=self._safe_date, reverse=reverse)
                elif campo == 'sistolica':
                    tensiones.sort(key=lambda x: x.get("valores", {}).get("sistolica", 0), reverse=reverse)
                elif campo == 'diastolica':
                    tensiones.sort(key=lambda x: x.get("valores", {}).get("diastolica", 0), reverse=reverse)

        return tensiones

    def _safe_date(self, record):
        dt = record.get("fecha", datetime.min)
        if isinstance(dt, dict) and "$date" in dt:
            try: return datetime.strptime(str(dt["$date"]).split(".")[0].replace("Z", ""), "%Y-%m-%dT%H:%M:%S")
            except: return datetime.min
        if isinstance(dt, str): 
            return datetime.min # Simplified, actually could parse if needed
        return dt

    def add_tension(self, id_paciente, data):
        data["_id"] = str(uuid.uuid4())
        data["id_paciente"] = id_paciente
        # Asignamos valores por defecto requeridos
        tension_data = {
            "_id": data["_id"],
            "id_paciente": data["id_paciente"],
            "valores": data["valores"],
            "fecha": data["fecha"],
            "estado": "final",
            "valoracion": "Manual"
        }
        tension_valida = Tension(**tension_data)
        self.db.add_tension(tension_valida.model_dump(by_alias=True))
        return tension_valida.id

    def delete_tension(self, tension_id):
        self.db.delete_tension(tension_id)
