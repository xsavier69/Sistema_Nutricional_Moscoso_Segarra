from datetime import datetime

class NutricionError(Exception):
    def __init__(self,mensaje=""):
        super().__init__(mensaje)
        self.mensaje=mensaje
        self.fecha_hora=datetime.now()

    def obtener_mensaje(self):return self.mensaje
