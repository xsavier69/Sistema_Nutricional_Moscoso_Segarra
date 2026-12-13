from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.conversiones import a_texto,a_numero,a_opcion
from modelo.enumeraciones import TipoNutriente,TipoRegla
from modelo.alerta import Alerta

class ReglaDeAlerta:
    GRAVEDAD_MINIMA=1
    GRAVEDAD_MAXIMA=5

    #id_persona e id_objetivo solo los tienen las reglas creadas a partir de un objetivo
    def __init__(self,nombre="",tipo=TipoRegla.LIMITE_MAXIMO,nutriente=None,limite=0,gravedad=1,id_persona=None,id_objetivo=None):
        self._nombre=nombre
        self._tipo=tipo
        self._nutriente=nutriente
        self._limite=limite
        self._gravedad=gravedad
        self._id_persona=id_persona
        self._id_objetivo=id_objetivo

    def get_nombre(self):return self._nombre
    def get_tipo(self):return self._tipo
    def get_nutriente(self):return self._nutriente
    def get_limite(self):return self._limite
    def get_gravedad(self):return self._gravedad
    def get_id_persona(self):return self._id_persona
    def get_id_objetivo(self):return self._id_objetivo

    def aplica_a(self,persona,fecha):
        """Las reglas generales valen para todos; las de un objetivo, solo para su persona mientras el objetivo esté vigente."""
        if self._id_persona is None:return True
        if self._id_persona!=persona.get_id():return False
        return any(map(lambda o:o.get_id()==self._id_objetivo and o.esta_vigente(fecha),persona.get_objetivos()))

    def validar_nombre(self,valor):return a_texto(valor,"nombre")
    def validar_tipo(self,valor):return a_opcion(valor,TipoRegla,"tipo de regla")
    def validar_nutriente(self,valor):return a_opcion(valor,TipoNutriente,"nutriente")
    def validar_limite(self,valor):return a_numero(valor,"límite")
    def validar_gravedad(self,valor):
        texto=str(valor).strip()
        if texto not in map(str,range(self.GRAVEDAD_MINIMA,self.GRAVEDAD_MAXIMA+1)):
            raise DatoInvalidoError("gravedad",texto)
        return int(texto)

    def usa_nutriente(self,tipo):
        return tipo in (TipoRegla.LIMITE_MAXIMO,TipoRegla.LIMITE_MINIMO)

    def validar(self):
        self.validar_nombre(self._nombre)
        if self.usa_nutriente(self.validar_tipo(self._tipo)):self.validar_nutriente(self._nutriente)
        self.validar_limite(self._limite)
        self.validar_gravedad(self._gravedad)

    def evaluar(self,persona,fecha,buscar_alimento):
        """Devuelve la alerta generada, o None si la regla se cumple ese día."""
        mensaje=None
        match self._tipo:
            case TipoRegla.LIMITE_MAXIMO|TipoRegla.LIMITE_MINIMO:
                valor=persona.calcular_totales_del_dia(fecha,buscar_alimento).obtener(self._nutriente)
                maximo=self._tipo==TipoRegla.LIMITE_MAXIMO
                if (valor>self._limite if maximo else valor<self._limite):
                    mensaje=f"{self._nutriente.name} {valor:.1f} {'supera el máximo' if maximo else 'no llega al mínimo'} de {self._limite:g}"
            case TipoRegla.BALANCE_CALORICO:
                balance=persona.calcular_totales_del_dia(fecha,buscar_alimento).obtener(TipoNutriente.CALORIAS)-persona.calcular_calorias_diarias()
                if abs(balance)>self._limite:
                    mensaje=f"balance calórico de {balance:+.0f} kcal fuera del margen de {self._limite:g}"
            case TipoRegla.COMIDAS_MINIMAS:
                comidas=persona.contar_comidas(fecha)
                if comidas<self._limite:mensaje=f"{comidas} comidas, menos del mínimo de {self._limite:g}"
        return Alerta(fecha,mensaje,self._gravedad,self._nombre) if mensaje else None

    def __str__(self):
        nutriente=f" {self._nutriente.name}" if self._nutriente else ""
        return f"{self._nombre}: {self._tipo.name}{nutriente} límite {self._limite:g} (gravedad {self._gravedad})"
