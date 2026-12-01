from datetime import date
from excepciones.nutricion_error import NutricionError
from modelo.enumeraciones import NivelActividad,Rol
from modelo.persona import Persona
from vista.vista import Vista

class VistaPersona(Vista):
    OPCIONES=((1,"Ver mi perfil"),(2,"Modificar mi perfil"),(3,"Registrar peso"),(4,"Ver evolución del peso"),
              (5,"Registrar persona"),(6,"Listar personas"),(7,"Modificar persona"),(8,"Eliminar persona"))

    def mostrar(self)->None:
        activo=True
        while activo:
            opcion=self._leer_opcion("Personas",self._permitidas(self.OPCIONES))
            cp=self._principal.get_controlador_persona()
            activa=self._principal.get_persona_activa()
            try:
                match opcion:
                    case 0:activo=False
                    case 1:self.mostrar_mensaje(activa)
                    case 2:
                        cp.modificar_persona(self.pedir_datos_persona(activa.get_id(),activa.get_rol(),activa.get_nombre_usuario()))
                        self.mostrar_mensaje("Perfil actualizado.")
                    case 3:self.pedir_peso()
                    case 4:self.mostrar_evolucion_peso(cp.obtener_evolucion_peso(self._elegir_persona()))
                    case 5:
                        cp.registrar_persona(self.pedir_datos_persona())
                        self.mostrar_mensaje("Persona registrada.")
                    case 6:self.mostrar_personas(cp.listar_personas())
                    case 7:
                        persona=self._pedir_campo("Id de la persona",lambda v:cp.buscar_persona(v.strip()))
                        cp.modificar_persona(self.pedir_datos_persona(persona.get_id(),usuario_actual=persona.get_nombre_usuario()))
                        self.mostrar_mensaje("Persona modificada.")
                    case 8:
                        cp.eliminar_persona(self._leer_texto("Id de la persona a eliminar"))
                        self.mostrar_mensaje("Persona eliminada.")
            except NutricionError as e:self.mostrar_error(e)
            activo=activo and self._principal.get_persona_activa() is not None

    def pedir_datos_persona(self,id=None,rol=None,usuario_actual=None)->Persona:
        """Pide cada dato por separado; id y rol fijos se pasan como argumento."""
        p=Persona()
        personas=self._principal.get_controlador_persona().listar_personas()
        id=id or self._pedir_campo("Id",lambda v:self._no_repetido(p.validar_id(v),list(map(lambda x:x.get_id(),personas)),"id"))
        nombre=self._pedir_campo("Nombre",p.validar_nombre)
        nacimiento=self._pedir_campo("Fecha de nacimiento (AAAA-MM-DD)",p.validar_fecha_nacimiento)
        sexo=self._pedir_campo("Sexo (M/F)",p.validar_sexo)
        altura=self._pedir_campo("Altura (cm)",p.validar_altura_cm)
        peso=self._pedir_campo("Peso (kg)",p.validar_peso_actual_kg)
        nivel=self._pedir_campo(f"Nivel de actividad ({self._lista_enum(NivelActividad)})",p.validar_nivel_actividad)
        usados=list(map(lambda x:x.get_nombre_usuario(),filter(lambda x:x.get_nombre_usuario()!=usuario_actual,personas)))
        usuario=self._pedir_campo("Nombre de usuario",lambda v:self._no_repetido(p.validar_nombre_usuario(v),usados,"nombre de usuario"))
        clave=self._pedir_campo(f"Clave (mínimo {Persona.LARGO_MINIMO_CLAVE} caracteres)",p.validar_clave)
        rol=rol or self._pedir_campo(f"Rol ({self._lista_enum(Rol)})",p.validar_rol)
        return Persona(id,nombre,nacimiento,sexo,altura,peso,nivel,usuario,clave,rol)

    def mostrar_personas(self,personas:list[Persona])->None:self._mostrar_lista(personas)

    def pedir_peso(self)->None:
        id=self._elegir_persona()
        p=Persona()
        fecha=self._pedir_campo("Fecha (AAAA-MM-DD, vacío = hoy)",lambda v:p.validar_fecha_peso(v.strip() or date.today()))
        peso=self._pedir_campo("Peso (kg)",p.validar_peso_actual_kg)
        self._principal.get_controlador_persona().registrar_peso(id,fecha,peso)
        self.mostrar_mensaje("Peso registrado.")

    def mostrar_evolucion_peso(self,historial:dict)->None:
        self._mostrar_lista(list(map(lambda par:f"{par[0]}: {par[1]:g} kg",historial.items())))
