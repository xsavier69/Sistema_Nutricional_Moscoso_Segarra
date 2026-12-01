from excepciones.nutricion_error import NutricionError

class DatoInvalidoError(NutricionError):
    def __init__(self,campo:str,valor_recibido:str):
        super().__init__()
        self._campo=campo
        self._valor_recibido=valor_recibido
    def obtener_mensaje(self)->str:
        return f"Dato inválido en {self._campo}: '{self._valor_recibido}'"
