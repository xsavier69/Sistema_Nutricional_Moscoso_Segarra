from excepciones.nutricion_error import NutricionError
from excepciones.persistencia_error import PersistenciaError
from persistencia.gestor_archivos import GestorArchivos
from modelo.repositorio import Repositorio
from controlador.controlador_persona import ControladorPersona
from controlador.controlador_alimento import ControladorAlimento
from controlador.controlador_consumo import ControladorConsumo
from controlador.controlador_seguimiento import ControladorSeguimiento
from controlador.controlador_reporte import ControladorReporte
from vista.vista_principal import VistaPrincipal

class ControladorPrincipal:
    def __init__(self,carpeta_datos="datos"):
        self.gestor_archivos=GestorArchivos(carpeta_datos)
        self.error_carga=None
        self._persona_activa=None
        self._crear_controladores([],[],[])

    def _crear_controladores(self,personas,alimentos,reglas):
        #un repositorio por cada tipo de dato, las reglas no tienen id
        self.controlador_persona=ControladorPersona(Repositorio("persona",personas))
        self.controlador_alimento=ControladorAlimento(self.controlador_persona,Repositorio("alimento",alimentos))
        self.controlador_consumo=ControladorConsumo(self.controlador_persona,self.controlador_alimento)
        self.controlador_seguimiento=ControladorSeguimiento(self.controlador_persona,self.controlador_alimento,Repositorio("regla",reglas,lambda r:(r.id_persona,r.nombre)))
        self.controlador_reporte=ControladorReporte(self.controlador_persona,self.controlador_alimento,self.controlador_seguimiento)

    def _cargar_datos(self):
        g=self.gestor_archivos
        self._crear_controladores(g.cargar_personas(),g.cargar_alimentos(),g.cargar_reglas())
        self.error_carga=None
        self._persona_activa=None

    def get_persona_activa(self):
        #al modificar cambia el objeto, por eso se busca otra vez
        if self._persona_activa is None:return None
        id=self._persona_activa.id
        self._persona_activa=None
        for persona in self.controlador_persona.listar_personas():
            if persona.id==id:self._persona_activa=persona
        return self._persona_activa

    def iniciar_sesion(self,nombre_usuario,clave):
        for persona in self.controlador_persona.listar_personas():
            if persona.nombre_usuario==nombre_usuario and persona.clave==clave:
                self._persona_activa=persona
                return persona
        raise NutricionError("Usuario o clave incorrectos.")

    def cerrar_sesion(self):self._persona_activa=None

    def restaurar_respaldo(self):
        self.gestor_archivos.restaurar_respaldo()
        self._cargar_datos()

    def iniciar(self):
        #con un archivo dañado se entra vacío y se ofrece restaurar
        try:self._cargar_datos()
        except PersistenciaError as e:self.error_carga=e
        try:VistaPrincipal(self).mostrar()
        finally:self.guardar_todo()

    def guardar_todo(self):
        g=self.gestor_archivos
        #no pisar el respaldo bueno
        if self.error_carga is None:g.crear_respaldo()
        g.guardar_personas(self.controlador_persona.listar_personas())
        g.guardar_alimentos(self.controlador_alimento.listar_alimentos())
        g.guardar_reglas(self.controlador_seguimiento.listar_reglas())

    def cerrar(self):self.guardar_todo()
