from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.enumeraciones import Rol
from modelo.conversiones import siguiente_id,buscar_por_id

class ControladorPersona:
    def __init__(self,personas):
        self._personas=personas

    def _contar_administradores(self,personas):
        return len(list(filter(lambda p:p.rol==Rol.ADMINISTRADOR,personas)))

    def _validar_usuario_unico(self,persona,personas):
        if any(map(lambda p:p.nombre_usuario==persona.nombre_usuario,personas)):
            raise DatoInvalidoError("nombre de usuario",f"{persona.nombre_usuario} (ya existe)")

    def registrar_persona(self,persona):
        persona.validar()
        if not self._personas and persona.rol!=Rol.ADMINISTRADOR:
            raise DatoInvalidoError("rol","la primera cuenta debe ser ADMINISTRADOR")
        self._validar_usuario_unico(persona,self._personas)
        persona.id=siguiente_id(self._personas)
        self._personas.append(persona)

    def modificar_persona(self,persona):
        persona.validar()
        anterior=self.buscar_persona(persona.id)
        otras=list(filter(lambda p:p is not anterior,self._personas))
        self._validar_usuario_unico(persona,otras)
        if not self._contar_administradores(otras+[persona]):
            raise DatoInvalidoError("rol","debe quedar al menos un ADMINISTRADOR")
        persona.conservar_registros(anterior)
        self._personas[self._personas.index(anterior)]=persona

    def eliminar_persona(self,id):
        persona=self.buscar_persona(id)
        if persona.rol==Rol.ADMINISTRADOR and self._contar_administradores(self._personas)==1:
            raise DatoInvalidoError("persona",f"{id} (es el último ADMINISTRADOR)")
        self._personas.remove(persona)

    def buscar_persona(self,id):
        return buscar_por_id(self._personas,id,"persona")

    def listar_personas(self):return list(self._personas)

    def registrar_peso(self,id,fecha,peso_kg):
        self.buscar_persona(id).registrar_peso(fecha,peso_kg)
    def obtener_evolucion_peso(self,id):return self.buscar_persona(id).get_historial_peso()
