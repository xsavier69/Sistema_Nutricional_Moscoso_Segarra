from excepciones.nutricion_error import NutricionError

class PersistenciaError(NutricionError):

    def __init__(self,ruta_archivo:str,detalle:str=""):
        super().__init__(detalle)
        self._ruta_archivo=ruta_archivo
    def obtener_mensaje(self)->str:
        return f"Error de archivo en '{self._ruta_archivo}': {self._mensaje}"
