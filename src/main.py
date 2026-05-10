import sys
import os

# Aseguramos que Python encuentre 'src' en el PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.controlador.main_controller import MainController

if __name__ == "__main__":
    app = MainController()
    app.run()
