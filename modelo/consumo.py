from datetime import date
from modelo.conversiones import a_id,a_numero,a_fecha,a_opcion
from modelo.enumeraciones import TipoComida

class Consumo:
    def __init__(self,id=0,fecha=None,id_alimento=0,cantidad_gramos=0,tipo_comida=TipoComida.DESAYUNO):
        self._id=id
        self._fecha=fecha or date.today()
        self._id_alimento=id_alimento
        self._cantidad_gramos=cantidad_gramos
        self._tipo_comida=tipo_comida

    def get_id(self):return self._id
    def set_id(self,id):self._id=id
    def get_fecha(self):return self._fecha
    def get_id_alimento(self):return self._id_alimento
    def get_cantidad_gramos(self):return self._cantidad_gramos
    def get_tipo_comida(self):return self._tipo_comida

    def validar_fecha(self,valor):return a_fecha(valor,"fecha",permitir_futura=False)
    def validar_id_alimento(self,valor):return a_id(valor,"id de alimento")
    def validar_cantidad_gramos(self,valor):return a_numero(valor,"cantidad en gramos",estricto=True)
    def validar_tipo_comida(self,valor):return a_opcion(valor,TipoComida,"tipo de comida")

    def set_cantidad_gramos(self,valor):self._cantidad_gramos=self.validar_cantidad_gramos(valor)

    def validar(self):
        self.validar_fecha(self._fecha)
        self.validar_id_alimento(self._id_alimento)
        self.validar_cantidad_gramos(self._cantidad_gramos)
        self.validar_tipo_comida(self._tipo_comida)

    def calcular_nutrientes(self,alimento):
        return alimento.calcular_nutrientes(self._cantidad_gramos)

    def __str__(self):
        return f"[{self._id}] {self._fecha} {self._tipo_comida.name}: {self._cantidad_gramos:g} g del alimento '{self._id_alimento}'"
