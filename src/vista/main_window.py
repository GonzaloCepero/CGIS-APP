import tkinter as tk
from tkinter import ttk

class MainWindow(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("Aplicación de Gestión de Pacientes y Tensiones - MVC")
        self.geometry("1100x700")

        # Configuración para usar clam por defecto
        style = ttk.Style(self)
        try:
            style.theme_use('clam')
        except:
            pass

        self.sidebar_frame = ttk.Frame(self, style="Sidebar.TFrame", width=200)
        self.sidebar_frame.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar_frame.pack_propagate(False) # Evitar que encoja al añadir botones
        
        self.content_frame = ttk.Frame(self)
        self.content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.create_sidebar()

        self.current_view = None

    def create_sidebar(self):
        # Título en el menú
        lbl_title = tk.Label(self.sidebar_frame, text="MED MANAGER", bg="#2f3640", fg="#f5f6fa", font=("Segoe UI", 16, "bold"))
        lbl_title.pack(pady=30, padx=10)

        # Botones
        btn_pacientes = ttk.Button(self.sidebar_frame, text="🧑‍⚕️ Pacientes", style="Sidebar.TButton", command=self.controller.show_pacientes)
        btn_pacientes.pack(fill=tk.X, padx=10, pady=5)

        btn_tensiones = ttk.Button(self.sidebar_frame, text="❤️ Tensiones", style="Sidebar.TButton", command=self.controller.show_tensiones)
        btn_tensiones.pack(fill=tk.X, padx=10, pady=5)
        
        btn_config = ttk.Button(self.sidebar_frame, text="⚙️ Ajustes", style="Sidebar.TButton", command=self.controller.open_config)
        btn_config.pack(fill=tk.X, padx=10, pady=40)

    def set_main_content(self, view_class, *args, **kwargs):
        """Elimina la vista anterior y monta una nueva en content_frame"""
        if self.current_view:
            self.current_view.destroy()
        
        self.current_view = view_class(self.content_frame, *args, **kwargs)
        self.current_view.pack(fill=tk.BOTH, expand=True)
        return self.current_view
