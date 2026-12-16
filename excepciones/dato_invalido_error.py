from excepciones.nutricion_error import NutricionError

class DatoInvalidoError(NutricionError):
    def __init__(self,campo,valor_recibido):
        super().__init__()
        self.campo=campo
        self.valor_recibido=valor_recibido
    def obtener_mensaje(self):
        return f"Dato inválido en {self.campo}: '{self.valor_recibido}'"
