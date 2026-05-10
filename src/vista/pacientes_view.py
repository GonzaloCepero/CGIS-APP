import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class PacientesView(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.create_widgets()
        
    def create_widgets(self):
        # --- Cabecera y Controles ---
        top_frame = ttk.Frame(self, style="Card.TFrame", padding=15)
        top_frame.pack(side=tk.TOP, fill=tk.X, padx=15, pady=15)
        
        lbl_titulo = tk.Label(top_frame, text="Gestión de Pacientes", font=("Segoe UI", 18, "bold"), bg="#f0f0f0")        
        lbl_titulo.pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Button(top_frame, text="✚ Nuevo Paciente", command=lambda: self.controller.open_paciente_form()).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="✎ Modificar", command=self.edit_paciente).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="🗑 Dar de Baja", command=self.delete_paciente).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="❤️ Ver sus Tensiones", command=self.ver_tensiones_paciente).pack(side=tk.LEFT, padx=5)
        
        # --- Filtros y Orden (Combinables) ---
        filters_frame = ttk.Frame(self, padding=10)
        filters_frame.pack(side=tk.TOP, fill=tk.X, padx=15)
        
        ttk.Label(filters_frame, text="Buscar:").pack(side=tk.LEFT, padx=5)
        self.var_busqueda = tk.StringVar()
        en_busqueda = ttk.Entry(filters_frame, textvariable=self.var_busqueda, width=20)
        en_busqueda.pack(side=tk.LEFT, padx=5)
        en_busqueda.bind("<KeyRelease>", lambda e: self.apply_filters())
        
        ttk.Label(filters_frame, text="Género:").pack(side=tk.LEFT, padx=5)
        self.combo_genero = ttk.Combobox(filters_frame, values=["Todos", "Masculino", "Femenino", "Otro"], state="readonly", width=12)
        self.combo_genero.set("Todos")
        self.combo_genero.pack(side=tk.LEFT, padx=5)
        self.combo_genero.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        
        ttk.Label(filters_frame, text="Ordenar por (1):").pack(side=tk.LEFT, padx=(15, 5))
        self.combo_orden1 = ttk.Combobox(filters_frame, values=["Defecto", "Nombre (A-Z)", "Nombre (Z-A)", "Edad (Menor-Mayor)", "Edad (Mayor-Menor)"], state="readonly", width=15)
        self.combo_orden1.set("Defecto")
        self.combo_orden1.pack(side=tk.LEFT, padx=5)
        self.combo_orden1.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        
        ttk.Label(filters_frame, text="Luego por (2):").pack(side=tk.LEFT, padx=(15, 5))
        self.combo_orden2 = ttk.Combobox(filters_frame, values=["Ninguno", "Nombre (A-Z)", "Nombre (Z-A)", "Edad (Menor-Mayor)", "Edad (Mayor-Menor)"], state="readonly", width=15)
        self.combo_orden2.set("Ninguno")
        self.combo_orden2.pack(side=tk.LEFT, padx=5)
        self.combo_orden2.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        
        # --- Tabla ---
        table_frame = ttk.Frame(self, padding=15)
        table_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        self.tree = ttk.Treeview(table_frame, columns=("id", "nombre", "apellido", "genero", "fecha_nac"), show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("nombre", text="Nombre")
        self.tree.heading("apellido", text="Apellido")
        self.tree.heading("genero", text="Género")
        self.tree.heading("fecha_nac", text="Fecha de Nacimiento")
        
        self.tree.column("id", width=0, stretch=tk.NO) 
        self.tree.column("nombre", width=150)
        self.tree.column("apellido", width=150)
        self.tree.column("genero", width=100)
        self.tree.column("fecha_nac", width=120)
        
        scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree.bind("<Double-1>", lambda event: self.ver_tensiones_paciente())
        
    def load_data(self, pacientes):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        self.lista_pacientes_actual = pacientes # Para edit
            
        for p in pacientes:
            fn = p.get("fechaNacimiento", "")
            if isinstance(fn, datetime):
                fn_str = fn.strftime("%Y-%m-%d")
            elif isinstance(fn, dict) and "$date" in fn:
                fn_str = str(fn["$date"]).replace("T", " ").split(".")[0].replace("Z", "").split(" ")[0]
            else:
                fn_str = str(fn).split(" ")[0] if fn else ""
                
            self.tree.insert("", tk.END, values=(
                p["_id"], 
                p.get("nombre", ""), 
                p.get("apellido", ""), 
                p.get("género", p.get("genero", "")).capitalize(), 
                fn_str
            ))

    def apply_filters(self):
        filtros = {
            "busqueda": self.var_busqueda.get(),
            "genero": self.combo_genero.get()
        }
        
        ordenes = []
        mapa_orden = {
            "Nombre (A-Z)": ("nombre", False),
            "Nombre (Z-A)": ("nombre", True),
            "Edad (Menor-Mayor)": ("edad", True), # Invertido porque fecha de nacimiento menor = mayor edad. Wait.
            "Edad (Mayor-Menor)": ("edad", False)
        }
        
        # Corrección de lógica de edad
        # Fecha de nacimiento más reciente = Más joven.
        # Edad (Menor-Mayor) -> Los más jovenes primero -> Fechas más recientes primero -> reverse=True.
        mapa_orden["Edad (Menor-Mayor)"] = ("edad", True)
        mapa_orden["Edad (Mayor-Menor)"] = ("edad", False)

        for cb in [self.combo_orden1, self.combo_orden2]:
            val = cb.get()
            if val in mapa_orden:
                ordenes.append(mapa_orden[val])
                
        self.controller.refresh_pacientes(filtros=filtros, orden_criterios=ordenes)

    def edit_paciente(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Atención", "Selecciona un paciente para modificarlo.")
            return
            
        paciente_id = self.tree.item(selected[0])['values'][0]
        paciente_obj = next((p for p in self.lista_pacientes_actual if p["_id"] == paciente_id), None)
        if paciente_obj:
            self.controller.open_paciente_form(paciente=paciente_obj)

    def delete_paciente(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Atención", "Selecciona un paciente para darlo de baja.")
            return
            
        paciente_id = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirmar", "¿Seguro que deseas dar de baja a este paciente? Las tensiones no deberían perderse, pero verifica las reglas de negocio."):
            self.controller.delete_paciente(paciente_id)
            
    def ver_tensiones_paciente(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Atención", "Selecciona un paciente.")
            return
        paciente_id = self.tree.item(selected[0])['values'][0]
        self.controller.show_tensiones(paciente_id_preseleccionado=paciente_id)
