from excepciones.nutricion_error import NutricionError
from modelo.conversiones import a_numero,a_opcion
from modelo.enumeraciones import TipoObjetivoPeso,TipoNutriente,TipoRegla
from modelo.objetivo import Objetivo

class ObjetivoPeso(Objetivo):
    #cambios de calorías sobre el mantenimiento que le sirven a una persona promedio
    DEFICIT_KCAL=500      #unos 0,5 kg menos por semana
    SUPERAVIT_KCAL=300    #ganar músculo sin acumular mucha grasa
    SUPERAVIT_MAXIMO_KCAL=500
    MARGEN_KCAL=250       #para mantenerse
    #gramos de proteína por kg de peso que pide cada meta
    PROTEINA_POR_KG={TipoObjetivoPeso.PERDER_PESO:1.2,TipoObjetivoPeso.MANTENER_PESO:1.0,TipoObjetivoPeso.GANAR_MASA_MUSCULAR:1.6}
    #límites razonables de la meta
    PERDIDA_MAXIMA_SEMANA_KG=1.0
    GANANCIA_MAXIMA_SEMANA_KG=0.5
    IMC_MINIMO=18.5        #no se puede bajar a bajo peso
    IMC_MAXIMO=30          #ni subir a obesidad
    DIFERENCIA_MANTENER_KG=2
    TOLERANCIA_MAXIMA_KG=5

    def __init__(self,id=0,fecha_inicio=None,fecha_fin=None,peso_meta_kg=0,tolerancia_kg=0,tipo=TipoObjetivoPeso.MANTENER_PESO):
        super().__init__(id,fecha_inicio,fecha_fin)
        self._peso_meta_kg=peso_meta_kg
        self._tolerancia_kg=tolerancia_kg
        self._tipo=tipo

    def get_tipo(self):return self._tipo

    def validar_tipo(self,valor):return a_opcion(valor,TipoObjetivoPeso,"meta")
    def validar_peso_meta_kg(self,valor):return a_numero(valor,"peso meta",estricto=True)
    def validar_tolerancia_kg(self,valor):
        tolerancia=a_numero(valor,"tolerancia",estricto=True)
        if tolerancia>self.TOLERANCIA_MAXIMA_KG:raise NutricionError(f"La tolerancia no puede pasar de {self.TOLERANCIA_MAXIMA_KG} kg.")
        return tolerancia

    def validar_meta_para(self,persona,valor,tipo,inicio,fin):
        """La meta tiene que ser alcanzable y sana para la persona en el tiempo del objetivo."""
        meta=self.validar_peso_meta_kg(valor)
        peso=persona.get_peso_actual_kg()
        semanas=max(1,(fin-inicio).days/7)
        minimo=self.IMC_MINIMO*(persona.get_altura_cm()/100)**2
        maximo=self.IMC_MAXIMO*(persona.get_altura_cm()/100)**2
        match tipo:
            case TipoObjetivoPeso.PERDER_PESO:
                if meta>=peso:raise NutricionError(f"Para perder peso la meta debe ser menor que el peso actual ({peso:g} kg).")
                if meta<minimo:raise NutricionError(f"Con {meta:g} kg el IMC queda en bajo peso: la meta mínima es {minimo:.1f} kg.")
                if peso-meta>self.PERDIDA_MAXIMA_SEMANA_KG*semanas:
                    raise NutricionError(f"Bajar {peso-meta:g} kg en {semanas:.0f} semanas es demasiado: como máximo "
                                         f"{self.PERDIDA_MAXIMA_SEMANA_KG:g} kg por semana (meta desde {peso-self.PERDIDA_MAXIMA_SEMANA_KG*semanas:.1f} kg "
                                         "o una fecha de fin más lejana).")
            case TipoObjetivoPeso.GANAR_MASA_MUSCULAR:
                if meta<=peso:raise NutricionError(f"Para ganar masa muscular la meta debe ser mayor que el peso actual ({peso:g} kg).")
                if meta>maximo:raise NutricionError(f"Con {meta:g} kg el IMC llega a obesidad: la meta máxima es {maximo:.1f} kg.")
                if meta-peso>self.GANANCIA_MAXIMA_SEMANA_KG*semanas:
                    raise NutricionError(f"Subir {meta-peso:g} kg en {semanas:.0f} semanas es demasiado: como máximo "
                                         f"{self.GANANCIA_MAXIMA_SEMANA_KG:g} kg de músculo por semana (meta hasta "
                                         f"{peso+self.GANANCIA_MAXIMA_SEMANA_KG*semanas:.1f} kg o una fecha de fin más lejana).")
            case _:
                if abs(meta-peso)>self.DIFERENCIA_MANTENER_KG:
                    raise NutricionError(f"Para mantener el peso la meta debe estar a {self.DIFERENCIA_MANTENER_KG} kg o menos "
                                         f"del peso actual ({peso:g} kg).")
        return meta

    def validar(self):
        super().validar()
        self.validar_tipo(self._tipo)
        self.validar_peso_meta_kg(self._peso_meta_kg)
        self.validar_tolerancia_kg(self._tolerancia_kg)

    def validar_para(self,persona):
        self.validar()
        self.validar_meta_para(persona,self._peso_meta_kg,self._tipo,self._fecha_inicio,self._fecha_fin)

    def _pesos(self,persona,desde,hasta):
        #pesos registrados dentro del periodo, en orden de fecha
        pesos=[]
        for fecha,peso in persona.get_historial_peso().items():
            if desde<=fecha<=hasta:pesos.append(peso)
        return pesos

    #buscar_alimento no se usa con el peso, pero mantiene la firma común de Objetivo
    def evaluar(self,persona,desde,hasta,buscar_alimento=None):
        pesos=self._pesos(persona,desde,hasta)
        if not pesos:return False
        match self._tipo:
            case TipoObjetivoPeso.PERDER_PESO:return pesos[-1]<=self._peso_meta_kg+self._tolerancia_kg
            case TipoObjetivoPeso.GANAR_MASA_MUSCULAR:return pesos[-1]>=self._peso_meta_kg-self._tolerancia_kg
            case _:return abs(pesos[-1]-self._peso_meta_kg)<=self._tolerancia_kg

    def calcular_cumplimiento(self,persona,desde,hasta,buscar_alimento=None):
        """100 si el último peso está en la meta; si no, el avance desde el primer peso del periodo."""
        pesos=self._pesos(persona,desde,hasta)
        if not pesos:return 0.0
        if self.evaluar(persona,desde,hasta):return 100.0
        inicial=abs(pesos[0]-self._peso_meta_kg)
        return max(0.0,100*(1-abs(pesos[-1]-self._peso_meta_kg)/inicial)) if inicial else 0.0

    def generar_reglas(self,persona):
        """Reglas con las calorías de mantenimiento de la persona, subidas o bajadas según la meta."""
        mantenimiento=persona.calcular_calorias_diarias()
        basal=persona.calcular_metabolismo_basal()
        proteina=self.PROTEINA_POR_KG[self._tipo]*persona.get_peso_actual_kg()
        reglas=[self._regla(persona,"proteína mínima",TipoRegla.LIMITE_MINIMO,TipoNutriente.PROTEINAS,proteina,2)]
        match self._tipo:
            case TipoObjetivoPeso.PERDER_PESO:
                #el déficit nunca deja comer menos que el metabolismo basal
                reglas.append(self._regla(persona,"calorías máximas (déficit)",TipoRegla.LIMITE_MAXIMO,TipoNutriente.CALORIAS,
                                          max(mantenimiento-self.DEFICIT_KCAL,basal),3))
                reglas.append(self._regla(persona,"calorías mínimas (metabolismo basal)",TipoRegla.LIMITE_MINIMO,TipoNutriente.CALORIAS,basal,4))
            case TipoObjetivoPeso.GANAR_MASA_MUSCULAR:
                reglas.append(self._regla(persona,"calorías mínimas (superávit)",TipoRegla.LIMITE_MINIMO,TipoNutriente.CALORIAS,
                                          mantenimiento+self.SUPERAVIT_KCAL,3))
                reglas.append(self._regla(persona,"calorías máximas (superávit)",TipoRegla.LIMITE_MAXIMO,TipoNutriente.CALORIAS,
                                          mantenimiento+self.SUPERAVIT_MAXIMO_KCAL,2))
            case _:
                reglas.append(self._regla(persona,"balance calórico",TipoRegla.BALANCE_CALORICO,None,self.MARGEN_KCAL,2))
        return reglas

    def __str__(self):
        meta=self._tipo.name.replace("_"," ").lower()
        return f"{super().__str__()} {meta}: {self._peso_meta_kg:g} kg (±{self._tolerancia_kg:g})"
