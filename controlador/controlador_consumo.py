from datetime import date
from modelo.repositorio import Repositorio
from modelo.conversiones import siguiente_id

class ControladorConsumo:
    def __init__(self,controlador_persona,controlador_alimento):
        self.controlador_persona=controlador_persona
        self.controlador_alimento=controlador_alimento

    def _buscar_consumo(self,persona,id_consumo):
        return Repositorio("consumo",persona.obtener_consumos(date.min,date.max)).buscar(id_consumo)

    def registrar_consumo(self,id,consumo):
        persona=self.controlador_persona.buscar_persona(id)
        consumo.validar()
        self.controlador_alimento.buscar_alimento(consumo.id_alimento)   #el alimento tiene que existir
        consumo.id=siguiente_id(persona.obtener_consumos(date.min,date.max))
        persona.agregar_consumo(consumo)

    def modificar_consumo(self,id,id_consumo,gramos):
        self._buscar_consumo(self.controlador_persona.buscar_persona(id),id_consumo).set_cantidad_gramos(gramos)

    def eliminar_consumo(self,id,id_consumo):
        persona=self.controlador_persona.buscar_persona(id)
        persona.eliminar_consumo(self._buscar_consumo(persona,id_consumo).id)

    def obtener_historial(self,id,desde,hasta):
        return self.controlador_persona.buscar_persona(id).obtener_consumos(desde,hasta)

    def calcular_totales_del_dia(self,id,fecha):
        persona=self.controlador_persona.buscar_persona(id)
        return persona.calcular_totales_del_dia(fecha,self.controlador_alimento.buscar_alimento)
