
class ControladorConsumo:
    def __init__(self,controlador_persona,controlador_alimento):
        self.controlador_persona=controlador_persona
        self.controlador_alimento=controlador_alimento

    def registrar_consumo(self,id,consumo):
        persona=self.controlador_persona.buscar_persona(id)
        consumo.validar()
        self.controlador_alimento.buscar_alimento(consumo.id_alimento)   #el alimento tiene que existir
        persona.agregar_consumo(consumo)

    def buscar_consumo(self,id,id_consumo):
        return self.controlador_persona.buscar_persona(id).buscar_consumo(id_consumo)

    def modificar_consumo(self,id,id_consumo,gramos):
        self.buscar_consumo(id,id_consumo).set_cantidad_gramos(gramos)

    def eliminar_consumo(self,id,id_consumo):
        persona=self.controlador_persona.buscar_persona(id)
        persona.eliminar_consumo(persona.buscar_consumo(id_consumo).id)

    def obtener_historial(self,id,desde,hasta):
        return self.controlador_persona.buscar_persona(id).obtener_consumos(desde,hasta)

    def calcular_totales_del_dia(self,id,fecha):
        persona=self.controlador_persona.buscar_persona(id)
        return persona.calcular_totales_del_dia(fecha,self.controlador_alimento.buscar_alimento)
