from functools import reduce
from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.conversiones import a_numero
from modelo.alimento import Alimento
from modelo.enumeraciones import CategoriaAlimento
from modelo.informacion_nutricional import InformacionNutricional

class Receta(Alimento):
    def __init__(self,id=0,nombre="",categoria=CategoriaAlimento.OTRO):
        super().__init__(id,nombre,categoria)
        self._ingredientes={}   #id_alimento -> gramos
        self._aportes={}        #id_alimento -> nutrientes que aporta

    def get_ingredientes(self):return dict(self._ingredientes)
    def validar_gramos(self,valor):return a_numero(valor,"gramos",estricto=True)

    def agregar_ingrediente(self,alimento,gramos):
        gramos=self.validar_gramos(gramos)
        clave=alimento.id
        if clave==self.id:raise DatoInvalidoError("ingrediente",clave)

        aporte=alimento.calcular_nutrientes(gramos)
        self._ingredientes[clave]=self._ingredientes.get(clave,0)+gramos
        self._aportes[clave]=self._aportes.get(clave,InformacionNutricional()).sumar(aporte)

    def actualizar_ingrediente(self,alimento):
        self._aportes[alimento.id]=alimento.calcular_nutrientes(self._ingredientes[alimento.id])

    def calcular_peso_total(self):return sum(self._ingredientes.values())

    def obtener_info_por_100g(self):
        total=reduce(lambda a,b:a.sumar(b),self._aportes.values(),InformacionNutricional())
        peso=self.calcular_peso_total()
        return total.escalar(100/peso) if peso else total

    def validar(self):
        self.validar_nombre(self.nombre)
        self.validar_categoria(self.categoria)
        if not self._ingredientes:raise DatoInvalidoError("ingredientes","sin ingredientes")

    def __str__(self):
        detalle=", ".join(map(lambda par:f"{par[0]}: {par[1]:g} g",self._ingredientes.items()))
        return f"{super().__str__()}\n    Receta de {self.calcular_peso_total():g} g -> {detalle}"
