from excepciones.nutricion_error import NutricionError
from modelo.conversiones import a_numero,a_opcion
from modelo.objetivo import Objetivo
from modelo.enumeraciones import TipoNutriente,TipoRegla

class ObjetivoNutricional(Objetivo):
    CALORIAS_SOBRE_MANTENIMIENTO=1000   #más que esto ya no es un objetivo sano
    def __init__(self,id=0,fecha_inicio=None,fecha_fin=None,nutriente=TipoNutriente.CALORIAS,valor_minimo=0,valor_maximo=0):
        super().__init__(id,fecha_inicio,fecha_fin)
        self._nutriente=nutriente
        self._valor_minimo=valor_minimo
        self._valor_maximo=valor_maximo

    def validar_nutriente(self,valor):return a_opcion(valor,TipoNutriente,"nutriente")
    def validar_valor_minimo(self,valor):return a_numero(valor,"valor mínimo")
    def validar_valor_maximo(self,valor,valor_minimo):
        return a_numero(valor,"valor máximo",minimo=valor_minimo,estricto=valor_minimo==0)

    def validar_maximo_para(self,persona,valor,valor_minimo,nutriente):
        """Con calorías, el máximo debe dar al menos el metabolismo basal y no pasar mucho del mantenimiento."""
        maximo=self.validar_valor_maximo(valor,valor_minimo)
        if nutriente==TipoNutriente.CALORIAS:
            basal=persona.calcular_metabolismo_basal()
            tope=persona.calcular_calorias_diarias()+self.CALORIAS_SOBRE_MANTENIMIENTO
            if maximo<basal:raise NutricionError(f"El máximo de calorías no puede quedar bajo el metabolismo basal ({basal:.0f} kcal).")
            if maximo>tope:raise NutricionError(f"El máximo de calorías no puede pasar de {tope:.0f} kcal (mantenimiento + {self.CALORIAS_SOBRE_MANTENIMIENTO}).")
        return maximo

    def validar_para(self,persona):
        self.validar()
        self.validar_maximo_para(persona,self._valor_maximo,self._valor_minimo,self._nutriente)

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

    def generar_reglas(self,persona):
        nombre=self._nutriente.name.lower()
        reglas=[]
        if self._valor_maximo>0:
            reglas.append(self._regla(persona,f"máximo de {nombre}",TipoRegla.LIMITE_MAXIMO,self._nutriente,self._valor_maximo,2))
        if self._valor_minimo>0:
            reglas.append(self._regla(persona,f"mínimo de {nombre}",TipoRegla.LIMITE_MINIMO,self._nutriente,self._valor_minimo,2))
        return reglas

    def __str__(self):
        return f"{super().__str__()} {self._nutriente.name} diario entre {self._valor_minimo:g} y {self._valor_maximo:g}"
