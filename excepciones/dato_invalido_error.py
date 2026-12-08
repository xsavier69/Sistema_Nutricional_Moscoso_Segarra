from excepciones.nutricion_error import NutricionError

class DatoInvalidoError(NutricionError):
    def __init__(self,campo,valor_recibido):
        super().__init__()
        self._campo=campo
        self._valor_recibido=valor_recibido
    def obtener_mensaje(self):
        return f"Dato inválido en {self._campo}: '{self._valor_recibido}'"
