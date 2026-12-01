from datetime import datetime

class NutricionError(Exception):
    def __init__(self,mensaje:str=""):
        super().__init__(mensaje)
        self._mensaje=mensaje
        self._fecha_hora=datetime.now()

    def obtener_mensaje(self)->str:return self._mensaje
