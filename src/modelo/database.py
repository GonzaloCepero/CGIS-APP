from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

class Database:
    """Clase de acceso a datos con inyección de dependencias para la URI de MongoDB."""

    def __init__(self, uri: str, db_name: str = "data"):
        """
        Inicializa la conexión a MongoDB.
        
        Args:
            uri: URI de conexión a MongoDB (inyectada desde .env).
            db_name: Nombre de la base de datos.
        """
        try:
            self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)
            self.client.admin.command('ping')  # Verificar conexión
            self.db = self.client[db_name]
            self.pacientes_col = self.db["pacientes"]
            self.tensiones_col = self.db["tensiones"]
        except ConnectionFailure as e:
            print(f"Error de conexión a MongoDB: {e}")
            self.client = None

    def get_pacientes(self):
        """Retorna todos los pacientes."""
        return list(self.pacientes_col.find())

    def add_paciente(self, paciente_dict):
        """Añade un nuevo paciente tras validarlo."""
        self.pacientes_col.insert_one(paciente_dict)

    def update_paciente(self, paciente_id, data):
        """Actualiza la información del paciente."""
        self.pacientes_col.update_one({"_id": paciente_id}, {"$set": data})

    def delete_paciente(self, paciente_id):
        """Borra un paciente y todas sus tensiones asociadas."""
        self.pacientes_col.delete_one({"_id": paciente_id})
        self.tensiones_col.delete_many({"id_paciente": paciente_id})

    def get_tensiones(self, paciente_id=None):
        """Devuelve las tensiones de un paciente concreto."""
        if paciente_id:
            return list(self.tensiones_col.find({"id_paciente": paciente_id}))
        return list(self.tensiones_col.find())

    def add_tension(self, tension_dict):
        """Añade un registro de tensión."""
        self.tensiones_col.insert_one(tension_dict)

    def delete_tension(self, tension_id):
        """Borra un registro de tensión."""
        self.tensiones_col.delete_one({"_id": tension_id})
