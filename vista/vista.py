from datetime import date
from excepciones.nutricion_error import NutricionError
from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.conversiones import a_texto,a_numero,a_fecha
from modelo.enumeraciones import Rol

class Vista:
    #las vistas piden los controladores al principal cada vez: tras restaurar el respaldo se recrean
    def __init__(self,principal):
        self._principal=principal

    def mostrar(self)->None:raise NotImplementedError

    def mostrar_mensaje(self,mensaje)->None:print(mensaje)
    def mostrar_error(self,error:NutricionError)->None:print(f"  ERROR: {error.obtener_mensaje()}")

    def _pedir_campo(self,etiqueta,validar):
        """Reintenta solo este campo hasta que la función de validación lo acepte."""
        valido=False
        while not valido:
            try:
                valor=validar(input(f"{etiqueta}: "))
                valido=True
            except NutricionError as e:self.mostrar_error(e)
        return valor

    def _leer_texto(self,etiqueta):return self._pedir_campo(etiqueta,lambda v:a_texto(v,etiqueta))
    def _leer_numero(self,etiqueta):return self._pedir_campo(etiqueta,lambda v:a_numero(v,etiqueta))
    def _leer_fecha(self,etiqueta):
        return self._pedir_campo(f"{etiqueta} (AAAA-MM-DD, vacío = hoy)",lambda v:a_fecha(v.strip() or date.today(),etiqueta))

    def _validar_opcion(self,valor,validas):
        if valor.strip() not in map(str,validas):raise DatoInvalidoError("opción",valor)
        return int(valor)

    def _leer_opcion(self,titulo,opciones,texto_cero="Volver"):
        print(f"\n=== {titulo} ===")
        for numero,texto in opciones:print(f"{numero}. {texto}")
        print(f"0. {texto_cero}")
        return self._pedir_campo("Opción",lambda v:self._validar_opcion(v,[0]+list(map(lambda o:o[0],opciones))))

    def _confirmar(self,pregunta):
        return self._pedir_campo(f"{pregunta} (s/n)",lambda v:self._validar_opcion({"s":"1","n":"0"}.get(v.strip().lower(),"x"),[0,1]))==1

    def _lista_enum(self,enumeracion):return ", ".join(f"{i} {m.name}" for i,m in enumerate(enumeracion,1))

    def _no_repetido(self,valor,existentes,campo):
        if valor in existentes:raise DatoInvalidoError(campo,f"{valor} (ya existe)")
        return valor

    #el menú solo ofrece las funciones del rol de la persona activa
    def _permitidas(self,opciones):
        permitidas=self._principal.get_persona_activa().get_rol().opciones_permitidas()
        return list(filter(lambda o:o[0] in permitidas,opciones))

    def _elegir_persona(self):
        """El usuario siempre trabaja sobre sí mismo; el administrador elige la persona."""
        activa=self._principal.get_persona_activa()
        if activa.get_rol()!=Rol.ADMINISTRADOR:return activa.get_id()
        buscar=self._principal.get_controlador_persona().buscar_persona
        return self._pedir_campo("Id de la persona (vacío = usted)",lambda v:buscar(v.strip()).get_id() if v.strip() else activa.get_id())

    def _mostrar_lista(self,elementos):
        for e in elementos:self.mostrar_mensaje(f"  {e}")
        if not elementos:self.mostrar_mensaje("  (sin datos)")
