import os
import tkinter.messagebox as messagebox

from src.modelo.database import Database
from src.controlador.paciente_controller import PacienteController
from src.controlador.tension_controller import TensionController
from src.vista.main_window import MainWindow
from src.vista.pacientes_view import PacientesView
from src.vista.tensiones_view import TensionesView
from src.vista.config import ConfigManager
from src.vista.forms.paciente_form import PacienteForm
from src.vista.forms.tension_form import TensionForm
from src.vista.forms.config_form import ConfigWindow


def _leer_env() -> dict:
    """Lee el archivo .env de la raíz del proyecto y retorna un dict con las variables."""
    env_vars = {}
    # Buscamos el .env en la raíz del proyecto (dos niveles arriba de este fichero)
    raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    env_path = os.path.join(raiz, ".env")
    if os.path.isfile(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for linea in f:
                linea = linea.strip()
                if linea and not linea.startswith("#") and "=" in linea:
                    clave, _, valor = linea.partition("=")
                    env_vars[clave.strip()] = valor.strip()
    return env_vars


class MainController:
    """Controlador principal: orquesta la inyección de dependencias y la navegación."""

    def __init__(self):
        # 1. Leer configuración desde .env
        env = _leer_env()
        uri = env.get("MONGODB_URI", "mongodb://localhost:27017/")
        db_name = env.get("MONGODB_DB_NAME", "data")

        # 2. Crear instancia de base de datos (Inyección de dependencias)
        self.db = Database(uri=uri, db_name=db_name)
        if self.db.client is None:
            messagebox.showerror(
                "Error de conexión",
                f"No se pudo conectar a MongoDB en:\n{uri}\n\n"
                "Asegúrate de que MongoDB esté ejecutándose y revisa el archivo .env."
            )

        # 3. Inyectar DB en los controladores de entidad
        self.paciente_controller = PacienteController(self.db)
        self.tension_controller = TensionController(self.db)

        # 4. Inicializar ventana y configuración visual
        self.root = MainWindow(self)
        self.config_manager = ConfigManager(self.root)
        self.config_manager.apply_config()

        # 5. Vista inicial
        self.show_pacientes()

    def run(self):
        self.root.mainloop()

    # --- NAVEGACIÓN ---
    def show_pacientes(self):
        self.pacientes_view = self.root.set_main_content(PacientesView, controller=self)
        self.refresh_pacientes()

    def show_tensiones(self, paciente_id_preseleccionado=None):
        self.tensiones_view = self.root.set_main_content(TensionesView, controller=self)
        self.refresh_tensiones(filtro_paciente_id=paciente_id_preseleccionado)

    def open_config(self):
        ConfigWindow(self.root, self.config_manager)

    # --- ACCIONES PACIENTES ---
    def refresh_pacientes(self, filtros=None, orden_criterios=None):
        pacientes = self.paciente_controller.get_pacientes(filtros=filtros, orden_criterios=orden_criterios)
        if hasattr(self, 'pacientes_view') and self.pacientes_view.winfo_exists():
            self.pacientes_view.load_data(pacientes)

    def open_paciente_form(self, paciente=None):
        action = "edit" if paciente else "add"
        PacienteForm(self.root, self, action=action, paciente=paciente)

    def save_paciente(self, action, paciente_id, data):
        if action == "add":
            self.paciente_controller.add_paciente(data)
        else:
            self.paciente_controller.update_paciente(paciente_id, data)
        self.refresh_pacientes()

    def delete_paciente(self, paciente_id):
        self.paciente_controller.delete_paciente(paciente_id)
        self.refresh_pacientes()

    # --- ACCIONES TENSIONES ---
    def refresh_tensiones(self, filtros=None, orden_criterios=None, filtro_paciente_id=None):
        if filtros is None:
            filtros = {}
        if filtro_paciente_id:
            filtros["id_paciente"] = filtro_paciente_id

        tensiones = self.tension_controller.get_tensiones(filtros=filtros, orden_criterios=orden_criterios)

        todos_pacientes = self.paciente_controller.get_pacientes()
        pacientes_dict = {p["_id"]: p for p in todos_pacientes}

        if hasattr(self, 'tensiones_view') and self.tensiones_view.winfo_exists():
            self.tensiones_view.load_data(tensiones, pacientes_dict)

    def open_tension_form(self, id_paciente=None):
        pacientes = self.paciente_controller.get_pacientes()
        TensionForm(self.root, self, pacientes, id_paciente_default=id_paciente)

    def save_tension(self, id_paciente, data):
        self.tension_controller.add_tension(id_paciente, data)
        if hasattr(self, 'tensiones_view') and self.tensiones_view.winfo_exists():
            self.tensiones_view.apply_filters()

    def delete_tension(self, tension_id):
        self.tension_controller.delete_tension(tension_id)
        if hasattr(self, 'tensiones_view') and self.tensiones_view.winfo_exists():
            self.tensiones_view.apply_filters()
