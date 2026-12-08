from modelo.conversiones import a_texto,a_opcion
from modelo.enumeraciones import CategoriaAlimento,TipoNutriente
from modelo.informacion_nutricional import InformacionNutricional

class Alimento:

    def __init__(self,id=0,nombre="",categoria=CategoriaAlimento.OTRO,info=None):
        self._id=id
        self._nombre=nombre
        self._categoria=categoria
        self._info=info or InformacionNutricional()

    def get_id(self):return self._id
    def set_id(self,id):self._id=id
    def get_nombre(self):return self._nombre
    def get_categoria(self):return self._categoria

    def validar_nombre(self,valor):return a_texto(valor,"nombre")
    def validar_categoria(self,valor):return a_opcion(valor,CategoriaAlimento,"categoría")

    def validar(self):
        self.validar_nombre(self._nombre)
        self.validar_categoria(self._categoria)
        for n in TipoNutriente:
            getattr(self._info,"validar_"+n.value)(self._info.obtener(n))

    def obtener_info_por_100g(self):return self._info
    def calcular_nutrientes(self,gramos):
        return self.obtener_info_por_100g().escalar(gramos/100)

    def __str__(self):
        return f"[{self._id}] {self._nombre} ({self._categoria.name}) por 100 g: {self.obtener_info_por_100g()}"
