from datetime import date
from excepciones.dato_invalido_error import DatoInvalidoError
from excepciones.entidad_no_encontrada_error import EntidadNoEncontradaError
from modelo.persona import Persona

class ControladorPersona:
    def __init__(self,personas:list[Persona]):
        self._personas=personas

    def registrar_persona(self,persona:Persona)->None:
        persona.validar()
        if any(map(lambda p:p.get_id()==persona.get_id(),self._personas)):
            raise DatoInvalidoError("id",f"{persona.get_id()} (ya existe)")
        self._personas.append(persona)

    def modificar_persona(self,persona:Persona)->None:
        persona.validar()
        anterior=self.buscar_persona(persona.get_id())
        persona.conservar_registros(anterior)
        self._personas[self._personas.index(anterior)]=persona

    def eliminar_persona(self,id:str)->None:self._personas.remove(self.buscar_persona(id))

    def buscar_persona(self,id:str)->Persona:
        persona=next(filter(lambda p:p.get_id()==id,self._personas),None)
        if persona is None:raise EntidadNoEncontradaError("persona",id)
        return persona

    def listar_personas(self)->list[Persona]:return list(self._personas)

    def registrar_peso(self,id:str,fecha:date,peso_kg:float)->None:
        self.buscar_persona(id).registrar_peso(fecha,peso_kg)
    def obtener_evolucion_peso(self,id:str)->dict:return self.buscar_persona(id).get_historial_peso()
