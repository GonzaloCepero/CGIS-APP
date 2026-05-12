from src.modelo.database import Database
from src.modelo.paciente import Paciente
from pydantic import ValidationError
from datetime import datetime
import uuid


class PacienteController:
    """Controlador de lógica de negocio para la entidad Paciente."""

    def __init__(self, db: Database):
        """
        Args:
            db: Instancia de Database inyectada desde el controlador principal.
        """
        self.db = db

    def get_pacientes(self, filtros=None, orden_criterios=None):
        """
        Obtiene los pacientes aplicando filtros y orden.
        
        Args:
            filtros: dict con claves como 'genero', 'busqueda'.
            orden_criterios: lista de tuplas ('campo', reverse_bool)
        """
        pacientes = self.db.get_pacientes()

        if filtros:
            if 'genero' in filtros and filtros['genero'] and filtros['genero'] != "Todos":
                pacientes = [
                    p for p in pacientes
                    if str(p.get("género", p.get("genero", ""))).lower() == filtros['genero'].lower()
                ]
            if 'busqueda' in filtros and filtros['busqueda']:
                bq = filtros['busqueda'].lower()
                pacientes = [
                    p for p in pacientes
                    if bq in p.get("nombre", "").lower() or bq in p.get("apellido", "").lower()
                ]

        if orden_criterios:
            for campo, reverse in reversed(orden_criterios):
                if campo == 'nombre':
                    pacientes.sort(key=lambda x: str(x.get("nombre", "")).lower(), reverse=reverse)
                elif campo in ('edad', 'fechaNacimiento'):
                    pacientes.sort(key=self._safe_date, reverse=reverse)
                elif campo == 'genero':
                    pacientes.sort(
                        key=lambda x: str(x.get("género", x.get("genero", ""))).lower(),
                        reverse=reverse
                    )

        return pacientes

    def _safe_date(self, p):
        fn = p.get("fechaNacimiento", datetime.today())
        if isinstance(fn, dict) and "$date" in fn:
            try:
                return datetime.strptime(str(fn["$date"]).split(".")[0].replace("Z", "").split(" ")[0], "%Y-%m-%d")
            except Exception:
                return datetime.today()
        elif isinstance(fn, str):
            try:
                return datetime.strptime(fn.split("T")[0].split(" ")[0], "%Y-%m-%d")
            except Exception:
                return datetime.today()
        elif isinstance(fn, datetime):
            return fn
        return datetime.today()

    def add_paciente(self, data: dict) -> str:
        """Valida con Pydantic e inserta un nuevo paciente. Retorna el id generado."""
        data["_id"] = str(uuid.uuid4())
        paciente_validado = Paciente(**data)
        self.db.add_paciente(paciente_validado.model_dump(by_alias=True))
        return paciente_validado.id

    def update_paciente(self, paciente_id: str, data: dict):
        """Valida con Pydantic y actualiza un paciente existente."""
        data["_id"] = paciente_id
        paciente_validado = Paciente(**data)
        dumped = paciente_validado.model_dump(by_alias=True)
        dumped.pop("_id", None)
        self.db.update_paciente(paciente_id, dumped)

    def delete_paciente(self, paciente_id: str):
        """Elimina el paciente y sus tensiones asociadas."""
        self.db.delete_paciente(paciente_id)
