import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class PacienteForm(tk.Toplevel):
    def __init__(self, parent, controller, action="add", paciente=None):
        super().__init__(parent)
        self.controller = controller
        self.action = action
        self.paciente = paciente
        self.paciente_id = paciente["_id"] if paciente else None
        
        self.title("Añadir Paciente" if action == "add" else "Modificar Paciente")
        self.geometry("400x350")
        self.transient(parent)
        self.grab_set() # Modal
        
        self.create_widgets()
        
    def create_widgets(self):
        ttk.Label(self, text="Nombre:").pack(pady=2)
        self.en_nombre = ttk.Entry(self, width=40)
        self.en_nombre.pack(pady=2)
        
        ttk.Label(self, text="Apellido:").pack(pady=2)
        self.en_apellido = ttk.Entry(self, width=40)
        self.en_apellido.pack(pady=2)
        
        ttk.Label(self, text="Género:").pack(pady=2)
        self.en_genero = ttk.Combobox(self, values=["masculino", "femenino", "otro"], width=37, state="readonly")
        self.en_genero.pack(pady=2)
        
        ttk.Label(self, text="Fecha Nacimiento (YYYY-MM-DD):").pack(pady=2)
        self.en_fecha = ttk.Entry(self, width=40)
        self.en_fecha.pack(pady=2)
        
        ttk.Button(self, text="Guardar", command=self.save).pack(pady=15)
        
        if self.paciente:
            self.en_nombre.insert(0, self.paciente.get("nombre", ""))
            self.en_apellido.insert(0, self.paciente.get("apellido", ""))
            gen = self.paciente.get("género", self.paciente.get("genero", ""))
            self.en_genero.set(gen.lower())
            
            fn = self.paciente.get("fechaNacimiento")
            if isinstance(fn, datetime):
                self.en_fecha.insert(0, fn.strftime("%Y-%m-%d"))
            elif isinstance(fn, dict) and "$date" in fn:
                self.en_fecha.insert(0, str(fn["$date"]).replace("T", " ").split(".")[0].replace("Z", "").split(" ")[0])
            else:
                self.en_fecha.insert(0, str(fn).split(" ")[0] if fn else "")
        else:
            self.en_genero.set("masculino")
                
    def save(self):
        try:
            fn_str = self.en_fecha.get()
            fn_date = datetime.strptime(fn_str, "%Y-%m-%d")
            
            data = {
                "nombre": self.en_nombre.get(),
                "apellido": self.en_apellido.get(),
                "género": self.en_genero.get(),
                "fechaNacimiento": fn_date
            }
            
            self.controller.save_paciente(self.action, self.paciente_id, data)
            self.destroy()
            
        except ValueError as e:
            messagebox.showerror("Error de formato", f"Comprueba que la fecha tenga formato AAAA-MM-DD\n\nDetalle interno:\n{e}", parent=self)
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {e}", parent=self)
