from datetime import date
from excepciones.dato_invalido_error import DatoInvalidoError
from excepciones.entidad_no_encontrada_error import EntidadNoEncontradaError
from modelo.consumo import Consumo
from modelo.informacion_nutricional import InformacionNutricional
from controlador.controlador_persona import ControladorPersona
from controlador.controlador_alimento import ControladorAlimento

class ControladorConsumo:
    def __init__(self,controlador_persona:ControladorPersona,controlador_alimento:ControladorAlimento):
        self._controlador_persona=controlador_persona
        self._controlador_alimento=controlador_alimento

    def _buscar_consumo(self,persona,id_consumo):
        consumo=next(filter(lambda c:c.get_id()==id_consumo,persona.obtener_consumos(date.min,date.max)),None)
        if consumo is None:raise EntidadNoEncontradaError("consumo",id_consumo)
        return consumo

    def registrar_consumo(self,id:str,consumo:Consumo)->None:
        persona=self._controlador_persona.buscar_persona(id)
        consumo.validar()
        self._controlador_alimento.buscar_alimento(consumo.get_id_alimento())   #el alimento debe existir
        if any(map(lambda c:c.get_id()==consumo.get_id(),persona.obtener_consumos(date.min,date.max))):
            raise DatoInvalidoError("id",f"{consumo.get_id()} (ya existe)")
        persona.agregar_consumo(consumo)

    def modificar_consumo(self,id:str,id_consumo:str,gramos:float)->None:
        self._buscar_consumo(self._controlador_persona.buscar_persona(id),id_consumo).set_cantidad_gramos(gramos)

    def eliminar_consumo(self,id:str,id_consumo:str)->None:
        persona=self._controlador_persona.buscar_persona(id)
        persona.eliminar_consumo(self._buscar_consumo(persona,id_consumo).get_id())

    def obtener_historial(self,id:str,desde:date,hasta:date)->list[Consumo]:
        return self._controlador_persona.buscar_persona(id).obtener_consumos(desde,hasta)

    def calcular_totales_del_dia(self,id:str,fecha:date)->InformacionNutricional:
        persona=self._controlador_persona.buscar_persona(id)
        return persona.calcular_totales_del_dia(fecha,self._controlador_alimento.buscar_alimento)
