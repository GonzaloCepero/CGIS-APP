import tkinter as tk
from tkinter import ttk, colorchooser

class ConfigWindow(tk.Toplevel):
    def __init__(self, parent, config_manager):
        super().__init__(parent)
        self.parent = parent
        self.config_manager = config_manager
        
        self.title("Configuración de Diseño")
        self.geometry("350x250")
        self.transient(parent)
        self.grab_set()
        
        self.configure(bg=config_manager.current_theme_bg)
        
        ttk.Label(self, text="Tamaño de Letra global:").pack(pady=10)
        
        font_frame = ttk.Frame(self)
        font_frame.pack(pady=5)
        
        self.val_font = tk.IntVar(value=self.config_manager.current_font_size)
        self.spin_font = ttk.Spinbox(font_frame, from_=6, to=36, textvariable=self.val_font, width=15, command=self.apply_font)
        self.spin_font.pack(side=tk.LEFT, padx=5)
        self.spin_font.bind("<Return>", lambda e: self.apply_font())
        
        ttk.Label(self, text="Color de Fondo Principal:").pack(pady=10)
        self.btn_color = tk.Button(self, text="🎨 Elegir Color", bg=self.config_manager.current_theme_bg, command=self.pick_color, font=("Segoe UI", 10, "bold"))
        self.btn_color.pack(pady=5)
        
    def apply_font(self):
        try:
            new_size = self.val_font.get()
            self.config_manager.current_font_size = new_size
            self.config_manager.apply_config()
        except tk.TclError:
            pass

    def pick_color(self):
        color = colorchooser.askcolor(title="Selecciona la paleta de colores", initialcolor=self.config_manager.current_theme_bg)
        if color and color[1]:
            hex_color = color[1]
            self.config_manager.current_theme_bg = hex_color
            self.btn_color.configure(bg=hex_color)
            self.config_manager.apply_config()
