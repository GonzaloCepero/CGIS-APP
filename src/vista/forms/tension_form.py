import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class TensionForm(tk.Toplevel):
    def __init__(self, parent, controller, pacientes, id_paciente_default=None):
        super().__init__(parent)
        self.controller = controller
        self.pacientes = pacientes
        self.id_paciente_default = id_paciente_default
        
        self.title("Añadir Tensión")
        self.geometry("400x350")
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
        
    def create_widgets(self):
        ttk.Label(self, text="Paciente:").pack(pady=2)
        
        # Mapeo id -> info para combobox y viceversa
        self.valores_cb = []
        self.map_index_to_id = {}
        for i, p in enumerate(self.pacientes):
            name = f"{p.get('nombre', '')} {p.get('apellido', '')} (ID: {p['_id']})"
            self.valores_cb.append(name)
            self.map_index_to_id[i] = p['_id']
            
        self.combo_pacientes = ttk.Combobox(self, values=self.valores_cb, state="readonly", width=45)
        self.combo_pacientes.pack(pady=2)
        
        # Preselección
        if self.id_paciente_default:
            for idx, pid in self.map_index_to_id.items():
                if pid == self.id_paciente_default:
                    self.combo_pacientes.current(idx)
                    break
        elif self.valores_cb:
            self.combo_pacientes.current(0)
        
        ttk.Label(self, text="Fecha y Hora (YYYY-MM-DD HH:MM):").pack(pady=2)
        self.en_fecha = ttk.Entry(self, width=30)
        self.en_fecha.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))
        self.en_fecha.pack(pady=2)
        
        ttk.Label(self, text="Sistólica (Alta):").pack(pady=2)
        self.en_sist = ttk.Entry(self, width=30)
        self.en_sist.pack(pady=2)
        
        ttk.Label(self, text="Diastólica (Baja):").pack(pady=2)
        self.en_dias = ttk.Entry(self, width=30)
        self.en_dias.pack(pady=2)
        
        ttk.Button(self, text="Guardar", command=self.save).pack(pady=15)
        
    def save(self):
        idx = self.combo_pacientes.current()
        if idx == -1:
            messagebox.showwarning("Atención", "Debes seleccionar un paciente.", parent=self)
            return
            
        id_paciente = self.map_index_to_id[idx]
        
        try:
            fn_str = self.en_fecha.get()
            fn_date = datetime.strptime(fn_str, "%Y-%m-%d %H:%M")
            sist = int(self.en_sist.get())
            dias = int(self.en_dias.get())
            
            data = {
                "valores": {"sistolica": sist, "diastolica": dias},
                "fecha": fn_date
            }
            
            self.controller.save_tension(id_paciente, data)
            self.destroy()
            
        except ValueError as e:
            messagebox.showerror("Error de formato", f"Recuerda: Fecha YYYY-MM-DD HH:MM y tensiones numéricas.\n\nDetalle:\n{e}", parent=self)
        except Exception as e:
             messagebox.showerror("Error", f"Error validando o guardando:\n{e}", parent=self)
