from datetime import date
from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.conversiones import a_fecha,texto_fecha
from modelo.regla_de_alerta import ReglaDeAlerta

class Objetivo:
    def __init__(self,id=0,fecha_inicio=None,fecha_fin=None):
        self._id=id
        self._fecha_inicio=fecha_inicio or date.today()
        self._fecha_fin=fecha_fin or date.today()

    def get_id(self):return self._id
    def get_fecha_inicio(self):return self._fecha_inicio
    def get_fecha_fin(self):return self._fecha_fin
    def set_id(self,id):self._id=id

    def validar_fecha_inicio(self,valor):return a_fecha(valor,"fecha de inicio")
    def validar_fecha_fin(self,valor,fecha_inicio):
        fecha=a_fecha(valor,"fecha de fin")
        if fecha<fecha_inicio:raise DatoInvalidoError("fecha de fin",str(valor))
        return fecha

    def validar(self):
        self.validar_fecha_fin(self._fecha_fin,self.validar_fecha_inicio(self._fecha_inicio))

    def validar_para(self,persona):
        """Validación con los datos de la persona; por defecto, la misma de siempre."""
        self.validar()

    def esta_vigente(self,fecha):return self._fecha_inicio<=fecha<=self._fecha_fin

    #buscar_alimento es una función id_alimento -> Alimento que entrega el controlador
    def evaluar(self,persona,desde,hasta,buscar_alimento):
        raise NotImplementedError
    def calcular_cumplimiento(self,persona,desde,hasta,buscar_alimento):
        raise NotImplementedError

    def generar_reglas(self,persona):
        """Reglas de alerta propias de la persona para alcanzar el objetivo."""
        raise NotImplementedError

    def _regla(self,persona,texto,tipo,nutriente,limite,gravedad):
        return ReglaDeAlerta(f"{persona.get_nombre()} - objetivo {self._id}: {texto}",tipo,nutriente,round(limite),gravedad,
                             persona.get_id(),self._id)

    def generar_mensaje(self,persona,buscar_alimento):
        hasta=min(self._fecha_fin,date.today())
        porcentaje=self.calcular_cumplimiento(persona,self._fecha_inicio,hasta,buscar_alimento)
        return f"{persona.get_nombre()}: {self} | cumplimiento {porcentaje:.0f}%"

    def __str__(self):
        return f"[{self._id}] del {texto_fecha(self._fecha_inicio)} al {texto_fecha(self._fecha_fin)}"
