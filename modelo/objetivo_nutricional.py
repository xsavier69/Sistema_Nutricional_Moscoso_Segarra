from modelo.conversiones import a_numero,a_opcion
from modelo.objetivo import Objetivo
from modelo.enumeraciones import TipoNutriente

class ObjetivoNutricional(Objetivo):
    def __init__(self,id=0,fecha_inicio=None,fecha_fin=None,nutriente=TipoNutriente.CALORIAS,valor_minimo=0,valor_maximo=0):
        super().__init__(id,fecha_inicio,fecha_fin)
        self._nutriente=nutriente
        self._valor_minimo=valor_minimo
        self._valor_maximo=valor_maximo

    def validar_nutriente(self,valor):return a_opcion(valor,TipoNutriente,"nutriente")
    def validar_valor_minimo(self,valor):return a_numero(valor,"valor mínimo")
    def validar_valor_maximo(self,valor,valor_minimo):
        return a_numero(valor,"valor máximo",minimo=valor_minimo)

    def validar(self):
        super().validar()
        self.validar_nutriente(self._nutriente)
        self.validar_valor_maximo(self._valor_maximo,self.validar_valor_minimo(self._valor_minimo))

    def calcular_cumplimiento(self,persona,desde,hasta,buscar_alimento):
        """Porcentaje de días con consumos, dentro del objetivo, que quedan en el rango."""
        dias=set(map(lambda c:c.get_fecha(),persona.obtener_consumos(max(desde,self._fecha_inicio),min(hasta,self._fecha_fin))))
        if not dias:return 0.0
        cumplidos=0
        for dia in dias:
            total=persona.calcular_totales_del_dia(dia,buscar_alimento).obtener(self._nutriente)
            if self._valor_minimo<=total<=self._valor_maximo:cumplidos+=1
        return 100*cumplidos/len(dias)

    def evaluar(self,persona,desde,hasta,buscar_alimento):
        return self.calcular_cumplimiento(persona,desde,hasta,buscar_alimento)==100

    def __str__(self):
        return f"{super().__str__()} {self._nutriente.name} diario entre {self._valor_minimo:g} y {self._valor_maximo:g}"
