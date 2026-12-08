from datetime import date
from excepciones.entidad_no_encontrada_error import EntidadNoEncontradaError
from modelo.conversiones import siguiente_id

class ControladorConsumo:
    def __init__(self,controlador_persona,controlador_alimento):
        self._controlador_persona=controlador_persona
        self._controlador_alimento=controlador_alimento

    def _buscar_consumo(self,persona,id_consumo):
        for consumo in persona.obtener_consumos(date.min,date.max):
            if consumo.get_id()==id_consumo:return consumo
        raise EntidadNoEncontradaError("consumo",id_consumo)

    def registrar_consumo(self,id,consumo):
        persona=self._controlador_persona.buscar_persona(id)
        consumo.validar()
        self._controlador_alimento.buscar_alimento(consumo.get_id_alimento())   #el alimento debe existir
        consumo.set_id(siguiente_id(persona.obtener_consumos(date.min,date.max)))
        persona.agregar_consumo(consumo)

    def modificar_consumo(self,id,id_consumo,gramos):
        self._buscar_consumo(self._controlador_persona.buscar_persona(id),id_consumo).set_cantidad_gramos(gramos)

    def eliminar_consumo(self,id,id_consumo):
        persona=self._controlador_persona.buscar_persona(id)
        persona.eliminar_consumo(self._buscar_consumo(persona,id_consumo).get_id())

    def obtener_historial(self,id,desde,hasta):
        return self._controlador_persona.buscar_persona(id).obtener_consumos(desde,hasta)

    def calcular_totales_del_dia(self,id,fecha):
        persona=self._controlador_persona.buscar_persona(id)
        return persona.calcular_totales_del_dia(fecha,self._controlador_alimento.buscar_alimento)
