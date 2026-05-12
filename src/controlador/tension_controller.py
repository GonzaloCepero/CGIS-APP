from src.modelo.database import Database
from src.modelo.tension import Tension
from pydantic import ValidationError
from datetime import datetime
import uuid


class TensionController:
    """Controlador de lógica de negocio para la entidad Tension."""

    def __init__(self, db: Database):
        """
        Args:
            db: Instancia de Database inyectada desde el controlador principal.
        """
        self.db = db

    def get_tensiones(self, filtros=None, orden_criterios=None):
        """
        Obtiene las tensiones aplicando filtros y ordenación combinables.
        
        Args:
            filtros: dict con claves como 'id_paciente', 'sistolica_min', 'sistolica_max',
                     'diastolica_min', 'diastolica_max'.
            orden_criterios: lista de tuplas ('campo', reverse_bool).
        """
        if filtros is None:
            filtros = {}

        paciente_id = filtros.get('id_paciente') if filtros else None
        tensiones = self.db.get_tensiones(paciente_id)

        if filtros:
            if filtros.get('sistolica_min') is not None:
                tensiones = [t for t in tensiones if t.get("valores", {}).get("sistolica", 0) >= filtros['sistolica_min']]
            if filtros.get('sistolica_max') is not None:
                tensiones = [t for t in tensiones if t.get("valores", {}).get("sistolica", 0) <= filtros['sistolica_max']]
            if filtros.get('diastolica_min') is not None:
                tensiones = [t for t in tensiones if t.get("valores", {}).get("diastolica", 0) >= filtros['diastolica_min']]
            if filtros.get('diastolica_max') is not None:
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
            try:
                return datetime.strptime(str(dt["$date"]).split(".")[0].replace("Z", ""), "%Y-%m-%dT%H:%M:%S")
            except Exception:
                return datetime.min
        if isinstance(dt, str):
            return datetime.min
        return dt

    def add_tension(self, id_paciente: str, data: dict) -> str:
        """Valida con Pydantic e inserta un nuevo registro de tensión. Retorna el id."""
        data["_id"] = str(uuid.uuid4())
        data["id_paciente"] = id_paciente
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

    def delete_tension(self, tension_id: str):
        """Elimina un registro de tensión."""
        self.db.delete_tension(tension_id)
