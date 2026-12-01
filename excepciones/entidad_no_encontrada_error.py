from excepciones.nutricion_error import NutricionError


class EntidadNoEncontradaError(NutricionError):
    def __init__(self,tipo_entidad:str,id:str):
        super().__init__()
        self._tipo_entidad=tipo_entidad
        self._id=id

    def obtener_mensaje(self)->str:
        return f"No se encontró {self._tipo_entidad} con id '{self._id}'"
