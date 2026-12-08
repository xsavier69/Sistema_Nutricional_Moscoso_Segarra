from excepciones.dato_invalido_error import DatoInvalidoError
from excepciones.entidad_no_encontrada_error import EntidadNoEncontradaError
from modelo.conversiones import siguiente_id

class ControladorSeguimiento:
    def __init__(self,controlador_persona,controlador_alimento,reglas):
        self._controlador_persona=controlador_persona
        self._controlador_alimento=controlador_alimento
        self._reglas=reglas

    def agregar_objetivo(self,id,objetivo):
        persona=self._controlador_persona.buscar_persona(id)
        objetivo.validar()
        objetivo.set_id(siguiente_id(persona.get_objetivos()))
        persona.agregar_objetivo(objetivo)

    def eliminar_objetivo(self,id,id_objetivo):
        persona=self._controlador_persona.buscar_persona(id)
        if not any(map(lambda o:o.get_id()==id_objetivo,persona.get_objetivos())):
            raise EntidadNoEncontradaError("objetivo",id_objetivo)
        persona.eliminar_objetivo(id_objetivo)

    def evaluar_objetivos(self,id,desde,hasta):
        persona=self._controlador_persona.buscar_persona(id)
        buscar=self._controlador_alimento.buscar_alimento
        resultados={}
        for objetivo in persona.get_objetivos():resultados[objetivo]=objetivo.evaluar(persona,desde,hasta,buscar)
        return resultados

    def detectar_alertas(self,id,fecha):
        persona=self._controlador_persona.buscar_persona(id)
        buscar=self._controlador_alimento.buscar_alimento
        alertas=list(filter(None,map(lambda r:r.evaluar(persona,fecha,buscar),self._reglas)))
        for alerta in alertas:persona.agregar_alerta(alerta)
        return alertas

    def agregar_regla(self,regla):
        regla.validar()
        if any(map(lambda r:r.get_nombre()==regla.get_nombre(),self._reglas)):
            raise DatoInvalidoError("nombre",f"{regla.get_nombre()} (ya existe)")
        self._reglas.append(regla)

    def eliminar_regla(self,nombre):
        for regla in self._reglas:
            if regla.get_nombre()==nombre:
                self._reglas.remove(regla)
                return
        raise EntidadNoEncontradaError("regla",nombre)

    def listar_reglas(self):return list(self._reglas)
