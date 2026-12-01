from datetime import date
from excepciones.dato_invalido_error import DatoInvalidoError
from excepciones.entidad_no_encontrada_error import EntidadNoEncontradaError
from modelo.enumeraciones import Rol
from modelo.persona import Persona

class ControladorPersona:
    def __init__(self,personas:list[Persona]):
        self._personas=personas

    def _contar_administradores(self,personas):
        return len(list(filter(lambda p:p.get_rol()==Rol.ADMINISTRADOR,personas)))

    def registrar_persona(self,persona:Persona)->None:
        persona.validar()
        if not self._personas and persona.get_rol()!=Rol.ADMINISTRADOR:
            raise DatoInvalidoError("rol","la primera cuenta debe ser ADMINISTRADOR")
        if any(map(lambda p:p.get_id()==persona.get_id(),self._personas)):
            raise DatoInvalidoError("id",f"{persona.get_id()} (ya existe)")
        if any(map(lambda p:p.get_nombre_usuario()==persona.get_nombre_usuario(),self._personas)):
            raise DatoInvalidoError("nombre de usuario",f"{persona.get_nombre_usuario()} (ya existe)")
        self._personas.append(persona)

    def modificar_persona(self,persona:Persona)->None:
        persona.validar()
        anterior=self.buscar_persona(persona.get_id())
        otras=list(filter(lambda p:p is not anterior,self._personas))
        if any(map(lambda p:p.get_nombre_usuario()==persona.get_nombre_usuario(),otras)):
            raise DatoInvalidoError("nombre de usuario",f"{persona.get_nombre_usuario()} (ya existe)")
        if not self._contar_administradores(otras+[persona]):
            raise DatoInvalidoError("rol","debe quedar al menos un ADMINISTRADOR")
        persona.conservar_registros(anterior)
        self._personas[self._personas.index(anterior)]=persona

    def eliminar_persona(self,id:str)->None:
        persona=self.buscar_persona(id)
        if persona.get_rol()==Rol.ADMINISTRADOR and self._contar_administradores(self._personas)==1:
            raise DatoInvalidoError("persona",f"{id} (es el último ADMINISTRADOR)")
        self._personas.remove(persona)

    def buscar_persona(self,id:str)->Persona:
        persona=next(filter(lambda p:p.get_id()==id,self._personas),None)
        if persona is None:raise EntidadNoEncontradaError("persona",id)
        return persona

    def listar_personas(self)->list[Persona]:return list(self._personas)

    def registrar_peso(self,id:str,fecha:date,peso_kg:float)->None:
        self.buscar_persona(id).registrar_peso(fecha,peso_kg)
    def obtener_evolucion_peso(self,id:str)->dict:return self.buscar_persona(id).get_historial_peso()
