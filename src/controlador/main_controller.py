from src.vista.main_window import MainWindow
from src.vista.pacientes_view import PacientesView
from src.vista.tensiones_view import TensionesView
from src.dependencias.config import ConfigManager
from src.repositorio.database import Database
from src.servicios.paciente_service import PacienteService
from src.servicios.tension_service import TensionService
from src.vista.forms.paciente_form import PacienteForm
from src.vista.forms.tension_form import TensionForm
from src.vista.forms.config_form import ConfigWindow
import tkinter.messagebox as messagebox

class MainController:
    def __init__(self):
        # 1. Repositorios y Servicios
        self.db = Database()
        if self.db.client is None:
            messagebox.showerror("Error", "No se pudo conectar a MongoDB en localhost:27017.\nAsegúrate de que esté ejecutándose.")
            
        self.paciente_service = PacienteService(self.db)
        self.tension_service = TensionService(self.db)
        
        # 2. Inicializar Ventana y Dependencias
        self.root = MainWindow(self)
        self.config_manager = ConfigManager(self.root)
        self.config_manager.apply_config()
        
        # Estado actual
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
        pacientes = self.paciente_service.get_pacientes(filtros=filtros, orden_criterios=orden_criterios)
        if hasattr(self, 'pacientes_view') and self.pacientes_view.winfo_exists():
            self.pacientes_view.load_data(pacientes)
            
    def open_paciente_form(self, paciente=None):
        action = "edit" if paciente else "add"
        PacienteForm(self.root, self, action=action, paciente=paciente)
        
    def save_paciente(self, action, paciente_id, data):
        if action == "add":
            self.paciente_service.add_paciente(data)
        else:
            self.paciente_service.update_paciente(paciente_id, data)
        self.refresh_pacientes()

    def delete_paciente(self, paciente_id):
        self.paciente_service.delete_paciente(paciente_id)
        self.refresh_pacientes()
        
    # --- ACCIONES TENSIONES ---
    def refresh_tensiones(self, filtros=None, orden_criterios=None, filtro_paciente_id=None):
        if filtros is None:
            filtros = {}
        if filtro_paciente_id:
            filtros["id_paciente"] = filtro_paciente_id
            
        tensiones = self.tension_service.get_tensiones(filtros=filtros, orden_criterios=orden_criterios)
        
        # Necesitamos también mandar el diccionario de pacientes a la vista para mapear id -> nombre
        todos_pacientes = self.paciente_service.get_pacientes()
        pacientes_dict = {p["_id"]: p for p in todos_pacientes}
        
        if hasattr(self, 'tensiones_view') and self.tensiones_view.winfo_exists():
            self.tensiones_view.load_data(tensiones, pacientes_dict)

    def open_tension_form(self, id_paciente=None):
        # Le pasamos la lista de pacientes para que el combobox pueda mostrar a quién se le añade
        pacientes = self.paciente_service.get_pacientes()
        TensionForm(self.root, self, pacientes, id_paciente_default=id_paciente)

    def save_tension(self, id_paciente, data):
        self.tension_service.add_tension(id_paciente, data)
        # Recargar la vista actual de tensiones
        if hasattr(self, 'tensiones_view') and self.tensiones_view.winfo_exists():
            self.tensiones_view.apply_filters() # Usa los filtros de la vista

    def delete_tension(self, tension_id):
        self.tension_service.delete_tension(tension_id)
        if hasattr(self, 'tensiones_view') and self.tensiones_view.winfo_exists():
            self.tensiones_view.apply_filters()
