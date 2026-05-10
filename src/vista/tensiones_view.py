import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class TensionesView(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.lista_pacientes_completa = []
        self.create_widgets()
        
    def create_widgets(self):
        # --- Cabecera y Controles ---
        top_frame = ttk.Frame(self, style="Card.TFrame", padding=15)
        top_frame.pack(side=tk.TOP, fill=tk.X, padx=15, pady=15)
        
        lbl_titulo = tk.Label(top_frame, text="Historial General de Tensiones", font=("Segoe UI", 18, "bold"), bg=top_frame.cget("background"))
        lbl_titulo.pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Button(top_frame, text="✚ Añadir Tensión", command=lambda: self.controller.open_tension_form(self.current_paciente_id_combo())).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="🗑 Eliminar Tensión", command=self.delete_tension).pack(side=tk.LEFT, padx=5)
        
        # --- Filtros Avanzados (Combinables) ---
        filters_frame = ttk.Frame(self, padding=10)
        filters_frame.pack(side=tk.TOP, fill=tk.X, padx=15)
        
        # Fila 1 - Filtros principales
        row1 = ttk.Frame(filters_frame)
        row1.pack(fill=tk.X, pady=2)
        
        ttk.Label(row1, text="Paciente:").pack(side=tk.LEFT, padx=5)
        self.combo_pacientes = ttk.Combobox(row1, state="readonly", width=30)
        self.combo_pacientes.pack(side=tk.LEFT, padx=5)
        self.combo_pacientes.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        
        ttk.Separator(row1, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=2)
        
        ttk.Label(row1, text="Sistólica Rango:").pack(side=tk.LEFT, padx=5)
        self.var_sist_min = tk.StringVar()
        self.var_sist_max = tk.StringVar()
        ttk.Entry(row1, textvariable=self.var_sist_min, width=5).pack(side=tk.LEFT)
        ttk.Label(row1, text="-").pack(side=tk.LEFT)
        ttk.Entry(row1, textvariable=self.var_sist_max, width=5).pack(side=tk.LEFT)
        
        ttk.Label(row1, text="Diastólica Rango:").pack(side=tk.LEFT, padx=(15, 5))
        self.var_dias_min = tk.StringVar()
        self.var_dias_max = tk.StringVar()
        ttk.Entry(row1, textvariable=self.var_dias_min, width=5).pack(side=tk.LEFT)
        ttk.Label(row1, text="-").pack(side=tk.LEFT)
        ttk.Entry(row1, textvariable=self.var_dias_max, width=5).pack(side=tk.LEFT)
        
        ttk.Button(row1, text="🔍 Aplicar", command=self.apply_filters).pack(side=tk.LEFT, padx=15)
        ttk.Button(row1, text="Limpiar", command=self.clear_filters).pack(side=tk.LEFT, padx=5)
        
        # Fila 2 - Ordenación
        row2 = ttk.Frame(filters_frame)
        row2.pack(fill=tk.X, pady=5)
        
        ttk.Label(row2, text="Ordenar por:").pack(side=tk.LEFT, padx=5)
        self.combo_orden = ttk.Combobox(row2, values=[
            "Fecha (Más nueva primero)",
            "Fecha (Más antigua primero)",
            "Sistólica (Alta a Baja)",
            "Sistólica (Baja a Alta)",
            "Diastólica (Alta a Baja)",
            "Diastólica (Baja a Alta)"
        ], state="readonly", width=25)
        self.combo_orden.set("Fecha (Más nueva primero)")
        self.combo_orden.pack(side=tk.LEFT, padx=5)
        self.combo_orden.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        
        # Cargar lista combos async (lo hace el load_data la primera vez o main_controller)
        
        # --- Tabla --- 
        table_frame = ttk.Frame(self, padding=15)
        table_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        self.tree = ttk.Treeview(table_frame, columns=("id", "paciente", "fecha", "sistolica", "diastolica", "estado"), show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("paciente", text="Paciente")
        self.tree.heading("fecha", text="Fecha de Toma")
        self.tree.heading("sistolica", text="Sistólica")
        self.tree.heading("diastolica", text="Diastólica")
        self.tree.heading("estado", text="Valoración / Estado")
        
        self.tree.column("id", width=0, stretch=tk.NO)
        self.tree.column("paciente", width=180)
        self.tree.column("fecha", width=140)
        self.tree.column("sistolica", width=90)
        self.tree.column("diastolica", width=90)
        self.tree.column("estado", width=150)
        
        scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
    def current_paciente_id_combo(self):
        val = self.combo_pacientes.get()
        if not val or val == "Todos los Pacientes": return None
        # val es "Nombre Apellido (ID)"
        try:
            return val.split(" (ID: ")[1].replace(")", "")
        except:
            return None

    def apply_filters(self):
        filtros = {}
        
        pid = self.current_paciente_id_combo()
        if pid:
            filtros["id_paciente"] = pid
            
        def get_int(val):
            try: return int(val)
            except: return None
            
        filtros["sistolica_min"] = get_int(self.var_sist_min.get())
        filtros["sistolica_max"] = get_int(self.var_sist_max.get())
        filtros["diastolica_min"] = get_int(self.var_dias_min.get())
        filtros["diastolica_max"] = get_int(self.var_dias_max.get())
        
        sel_ord = self.combo_orden.get()
        orden = []
        if sel_ord == "Fecha (Más nueva primero)": orden.append(("fecha", True))
        elif sel_ord == "Fecha (Más antigua primero)": orden.append(("fecha", False))
        elif sel_ord == "Sistólica (Alta a Baja)": orden.append(("sistolica", True))
        elif sel_ord == "Sistólica (Baja a Alta)": orden.append(("sistolica", False))
        elif sel_ord == "Diastólica (Alta a Baja)": orden.append(("diastolica", True))
        elif sel_ord == "Diastólica (Baja a Alta)": orden.append(("diastolica", False))

        self.controller.refresh_tensiones(filtros=filtros, orden_criterios=orden)
        
    def clear_filters(self):
        self.var_sist_min.set("")
        self.var_sist_max.set("")
        self.var_dias_min.set("")
        self.var_dias_max.set("")
        self.combo_pacientes.set("Todos los Pacientes")
        self.apply_filters()

    def load_data(self, tensiones, pacientes_dict):
        # Actualizar combobox de pacientes si es la primera vez
        if not self.combo_pacientes["values"]:
            valores = ["Todos los Pacientes"]
            for pid, p in pacientes_dict.items():
                valores.append(f"{p.get('nombre', '')} {p.get('apellido', '')} (ID: {pid})")
            self.combo_pacientes["values"] = valores
            # Si vinimos preseleccionados desde el controlador, lo marca:
            # (Se gestiona si ya tenía algo puesto o si self.controller nos pasa el ID, 
            # pero el reset se hace desde MainController)

        for item in self.tree.get_children():
            self.tree.delete(item)
            
        for t in tensiones:
            f = t.get("fecha")
            f_str = ""
            if isinstance(f, datetime):
                f_str = f.strftime("%Y-%m-%d %H:%M")
            elif isinstance(f, dict) and "$date" in f:
                 f_str = str(f["$date"]).replace("T", " ").split(".")[0].replace("Z", "")
            else:
                 f_str = str(f)

            vals = t.get("valores", {})
            p = pacientes_dict.get(t.get("id_paciente"), {})
            nombre_p = f"{p.get('nombre', 'Desconocido')} {p.get('apellido', '')}"
            
            self.tree.insert("", tk.END, values=(
                t["_id"], 
                nombre_p,
                f_str, 
                vals.get("sistolica"), 
                vals.get("diastolica"), 
                t.get("valoracion", t.get("estado", ""))
            ))
            
    def delete_tension(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Atención", "Selecciona una tensión para eliminar.")
            return
        tension_id = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirmar", "¿Eliminar este registro permanentemente?"):
            self.controller.delete_tension(tension_id)
