from datetime import date
from excepciones.dato_invalido_error import DatoInvalidoError
from excepciones.entidad_no_encontrada_error import EntidadNoEncontradaError
from modelo.objetivo import Objetivo
from modelo.alerta import Alerta
from modelo.regla_de_alerta import ReglaDeAlerta
from controlador.controlador_persona import ControladorPersona
from controlador.controlador_alimento import ControladorAlimento

class ControladorSeguimiento:
    def __init__(self,controlador_persona:ControladorPersona,controlador_alimento:ControladorAlimento,reglas:list[ReglaDeAlerta]):
        self._controlador_persona=controlador_persona
        self._controlador_alimento=controlador_alimento
        self._reglas=reglas

    def agregar_objetivo(self,id:str,objetivo:Objetivo)->None:
        persona=self._controlador_persona.buscar_persona(id)
        objetivo.validar()
        if any(map(lambda o:o.get_id()==objetivo.get_id(),persona.get_objetivos())):
            raise DatoInvalidoError("id",f"{objetivo.get_id()} (ya existe)")
        persona.agregar_objetivo(objetivo)

    def eliminar_objetivo(self,id:str,id_objetivo:str)->None:
        persona=self._controlador_persona.buscar_persona(id)
        if not any(map(lambda o:o.get_id()==id_objetivo,persona.get_objetivos())):
            raise EntidadNoEncontradaError("objetivo",id_objetivo)
        persona.eliminar_objetivo(id_objetivo)

    def evaluar_objetivos(self,id:str,desde:date,hasta:date)->dict[Objetivo,bool]:
        persona=self._controlador_persona.buscar_persona(id)
        buscar=self._controlador_alimento.buscar_alimento
        return {o:o.evaluar(persona,desde,hasta,buscar) for o in persona.get_objetivos()}

    def detectar_alertas(self,id:str,fecha:date)->list[Alerta]:
        persona=self._controlador_persona.buscar_persona(id)
        buscar=self._controlador_alimento.buscar_alimento
        alertas=list(filter(None,map(lambda r:r.evaluar(persona,fecha,buscar),self._reglas)))
        for alerta in alertas:persona.agregar_alerta(alerta)
        return alertas

    def agregar_regla(self,regla:ReglaDeAlerta)->None:
        regla.validar()
        if any(map(lambda r:r.get_nombre()==regla.get_nombre(),self._reglas)):
            raise DatoInvalidoError("nombre",f"{regla.get_nombre()} (ya existe)")
        self._reglas.append(regla)

    def eliminar_regla(self,nombre:str)->None:
        regla=next(filter(lambda r:r.get_nombre()==nombre,self._reglas),None)
        if regla is None:raise EntidadNoEncontradaError("regla",nombre)
        self._reglas.remove(regla)

    def listar_reglas(self)->list[ReglaDeAlerta]:return list(self._reglas)
