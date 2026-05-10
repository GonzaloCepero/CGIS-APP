import tkinter as tk
from tkinter import ttk, colorchooser, font as tkfont

class ConfigManager:
    """Clase para manejar configuración visual de la app (Temas y Fuentes)"""
    def __init__(self, root):
        self.root = root
        self.current_theme_bg = "#f5f6fa"  # Color de fondo moderno por defecto
        self.current_font_size = 11

    def apply_config(self):
        size = self.current_font_size
        
        # Actualización global de las fuentes de Tkinter
        default_font = tkfont.nametofont("TkDefaultFont")
        default_font.configure(size=size, family="Segoe UI")
        text_font = tkfont.nametofont("TkTextFont")
        text_font.configure(size=size, family="Segoe UI")
        fixed_font = tkfont.nametofont("TkFixedFont")
        fixed_font.configure(size=size)
        heading_font = tkfont.nametofont("TkHeadingFont")
        heading_font.configure(size=size, weight="bold", family="Segoe UI")
        
        # Calculamos una luminancia básica para que el texto sea legible
        hc = self.current_theme_bg.lstrip('#')
        if len(hc) == 6:
            r, g, b = tuple(int(hc[i:i+2], 16) for i in (0, 2, 4))
        else:
            r, g, b = 245, 246, 250
            
        luminance = (r * 299 + g * 587 + b * 114) / 1000
        
        if luminance < 128:
            fg_color = "#ffffff"
            tree_bg = "#2d3436"
            sel_bg = "#0984e3"
            card_bg = "#2d3436"
        else:
            fg_color = "#2d3436"
            tree_bg = "#ffffff"
            sel_bg = "#0984e3"
            card_bg = "#ffffff"
        
        # Actualización de estilos ttk
        style = ttk.Style()
        
        style.configure(".", background=self.current_theme_bg, foreground=fg_color, font=("Segoe UI", size))
        style.configure("Treeview", background=tree_bg, foreground=fg_color, fieldbackground=tree_bg, rowheight=int(size*2.5), borderwidth=0)
        style.map("Treeview", background=[("selected", sel_bg)], foreground=[("selected", "#ffffff")])
        style.configure("Treeview.Heading", font=("Segoe UI", size, "bold"), background="#dfe6e9", foreground="#2d3436", borderwidth=0)
        style.configure("TButton", padding=8, font=("Segoe UI", size, "bold"))
        style.configure("Sidebar.TFrame", background="#2f3640")
        style.configure("Sidebar.TButton", background="#2f3640", foreground="#f5f6fa", padding=15, font=("Segoe UI", size+1)) # Botones del sidebar
        style.map("Sidebar.TButton", background=[("active", "#353b48")])
        
        style.configure("Card.TFrame", background=card_bg, relief="flat")
        
        self.root.configure(bg=self.current_theme_bg)
        
        # Iterar sobre todos los toplevels para aplicar el fondo
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Toplevel):
                widget.configure(bg=self.current_theme_bg)
