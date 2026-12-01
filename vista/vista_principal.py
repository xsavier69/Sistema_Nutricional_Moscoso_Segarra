from excepciones.nutricion_error import NutricionError
from modelo.enumeraciones import Rol
from vista.vista import Vista
from vista.vista_persona import VistaPersona
from vista.vista_alimentacion import VistaAlimentacion
from vista.vista_seguimiento import VistaSeguimiento

class VistaPrincipal(Vista):
    OPCION_RESPALDO=33   #número de "restaurar respaldo" en Rol.opciones_permitidas()

    def __init__(self,principal):
        super().__init__(principal)
        self._vista_persona=VistaPersona(principal)
        self._vista_alimentacion=VistaAlimentacion(principal)
        self._vista_seguimiento=VistaSeguimiento(principal)
        self._activo=True

    def mostrar(self)->None:
        error=self._principal.get_error_carga()
        if error:
            self.mostrar_error(error)
            if self._confirmar("Los datos están dañados. ¿Restaurar el respaldo?"):self._restaurar()
        while self._activo:
            if not self._principal.get_controlador_persona().listar_personas():self._crear_administrador()
            else:
                match self._leer_opcion("Sistema de seguimiento nutricional",((1,"Iniciar sesión"),),"Salir"):
                    case 0:self.salir()
                    case 1:self.pedir_credenciales()

    def _crear_administrador(self):
        self.mostrar_mensaje("\nNo hay cuentas registradas: cree la cuenta del administrador.")
        try:
            self._principal.get_controlador_persona().registrar_persona(self._vista_persona.pedir_datos_persona(rol=Rol.ADMINISTRADOR))
            self.mostrar_mensaje("Administrador creado. Ya puede iniciar sesión.")
        except NutricionError as e:self.mostrar_error(e)

    def pedir_credenciales(self)->None:
        usuario=self._leer_texto("Usuario")
        clave=self._leer_texto("Clave")
        try:
            persona=self._principal.iniciar_sesion(usuario,clave)
            self.mostrar_mensaje(f"Bienvenido/a, {persona.get_nombre()} ({persona.get_rol().name})")
        except NutricionError as e:
            self.mostrar_error(e)
            return
        en_sesion=True
        while en_sesion:
            activa=self._principal.get_persona_activa()
            opciones=[(1,"Personas"),(2,"Alimentación y consumos"),(3,"Seguimiento y reportes")]
            if self.OPCION_RESPALDO in activa.get_rol().opciones_permitidas():opciones.append((4,"Restaurar respaldo"))
            en_sesion=self.procesar_opcion(self._leer_opcion(f"Menú de {activa.get_nombre()}",opciones,"Cerrar sesión"))
            #si la persona activa se eliminó a sí misma, la sesión termina
            en_sesion=en_sesion and self._principal.get_persona_activa() is not None
        self._principal.cerrar_sesion()

    def procesar_opcion(self,opcion:int)->bool:
        """Ejecuta la opción del menú de sesión; devuelve False si la sesión termina."""
        match opcion:
            case 0:return False
            case 1:self._vista_persona.mostrar()
            case 2:self._vista_alimentacion.mostrar()
            case 3:self._vista_seguimiento.mostrar()
            case 4:
                if self._confirmar("Se perderán los cambios no guardados. ¿Restaurar?") and self._restaurar():
                    self.mostrar_mensaje("Vuelva a iniciar sesión.")
                    return False
        return True

    def _restaurar(self):
        try:
            self._principal.restaurar_respaldo()
            self.mostrar_mensaje("Respaldo restaurado.")
            return True
        except NutricionError as e:
            self.mostrar_error(e)
            return False

    def salir(self)->None:
        self._activo=False
        self.mostrar_mensaje("Datos guardados. Hasta luego.")
