from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.enumeraciones import Rol

class ControladorPersona:
    def __init__(self,repositorio):
        self.repositorio=repositorio

    def _contar_administradores(self,personas):
        return len(list(filter(lambda p:p.rol==Rol.ADMINISTRADOR,personas)))

    def _validar_usuario_unico(self,persona,personas):
        if any(map(lambda p:p.nombre_usuario==persona.nombre_usuario,personas)):
            raise DatoInvalidoError("nombre de usuario",f"{persona.nombre_usuario} (ya existe)")

    def registrar_persona(self,persona):
        persona.validar()
        if not self.repositorio.listar() and persona.rol!=Rol.ADMINISTRADOR:
            raise DatoInvalidoError("rol","la primera cuenta debe ser ADMINISTRADOR")
        self._validar_usuario_unico(persona,self.repositorio.listar())
        self.repositorio.agregar(persona)

    def modificar_persona(self,persona):
        persona.validar()
        anterior=self.buscar_persona(persona.id)
        otras=self.repositorio.filtrar(lambda p:p is not anterior)
        self._validar_usuario_unico(persona,otras)
        if not self._contar_administradores(otras+[persona]):
            raise DatoInvalidoError("rol","debe quedar al menos un ADMINISTRADOR")
        persona.conservar_registros(anterior)
        self.repositorio.guardar(persona)

    def eliminar_persona(self,id):
        persona=self.buscar_persona(id)
        if persona.rol==Rol.ADMINISTRADOR and self._contar_administradores(self.repositorio.listar())==1:
            raise DatoInvalidoError("persona",f"{id} (es el último ADMINISTRADOR)")
        self.repositorio.eliminar(id)

    def buscar_persona(self,id):
        return self.repositorio.buscar(id)

    def obtener_todos(self):return self.repositorio.todos()
    def listar_personas(self):return self.repositorio.listar()

    def registrar_peso(self,id,fecha,peso_kg):
        self.buscar_persona(id).registrar_peso(fecha,peso_kg)
    def obtener_evolucion_peso(self,id):return self.buscar_persona(id).get_historial_peso()
