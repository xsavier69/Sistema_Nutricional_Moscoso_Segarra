from excepciones.dato_invalido_error import DatoInvalidoError
from excepciones.persistencia_error import PersistenciaError
from persistencia.gestor_archivos import GestorArchivos
from controlador.controlador_persona import ControladorPersona
from controlador.controlador_alimento import ControladorAlimento
from controlador.controlador_consumo import ControladorConsumo
from controlador.controlador_seguimiento import ControladorSeguimiento
from controlador.controlador_reporte import ControladorReporte
from vista.vista_principal import VistaPrincipal

class ControladorPrincipal:
    def __init__(self,carpeta_datos="datos"):
        self._gestor_archivos=GestorArchivos(carpeta_datos)
        self._error_carga=None
        self._persona_activa=None
        self._crear_controladores([],[],[])

    def _crear_controladores(self,personas,alimentos,reglas):
        self._controlador_persona=ControladorPersona(personas)
        self._controlador_alimento=ControladorAlimento(self._controlador_persona,alimentos)
        self._controlador_consumo=ControladorConsumo(self._controlador_persona,self._controlador_alimento)
        self._controlador_seguimiento=ControladorSeguimiento(self._controlador_persona,self._controlador_alimento,reglas)
        self._controlador_reporte=ControladorReporte(self._controlador_persona,self._controlador_alimento,self._controlador_seguimiento)

    def _cargar_datos(self):
        g=self._gestor_archivos
        self._crear_controladores(g.cargar_personas(),g.cargar_alimentos(),g.cargar_reglas())
        self._error_carga=None
        self._persona_activa=None

    def get_controlador_persona(self):return self._controlador_persona
    def get_controlador_alimento(self):return self._controlador_alimento
    def get_controlador_consumo(self):return self._controlador_consumo
    def get_controlador_seguimiento(self):return self._controlador_seguimiento
    def get_controlador_reporte(self):return self._controlador_reporte
    def get_error_carga(self):return self._error_carga
    def get_persona_activa(self):
        #se busca de nuevo por id: si la persona se modificó, se devuelve la versión actual (None si se eliminó)
        if self._persona_activa is None:return None
        id=self._persona_activa.get_id()
        self._persona_activa=None
        for persona in self._controlador_persona.listar_personas():
            if persona.get_id()==id:self._persona_activa=persona
        return self._persona_activa

    def iniciar_sesion(self,nombre_usuario,clave):
        for persona in self._controlador_persona.listar_personas():
            if persona.get_nombre_usuario()==nombre_usuario and persona.get_clave()==clave:
                self._persona_activa=persona
                return persona
        raise DatoInvalidoError("credenciales",nombre_usuario)

    def cerrar_sesion(self):self._persona_activa=None

    def restaurar_respaldo(self):
        """Recupera los .dat desde el respaldo y los vuelve a cargar."""
        self._gestor_archivos.restaurar_respaldo()
        self._cargar_datos()

    def iniciar(self):
        #un archivo dañado no detiene el programa: se arranca vacío y la vista ofrece restaurar
        try:self._cargar_datos()
        except PersistenciaError as e:self._error_carga=e
        try:VistaPrincipal(self).mostrar()
        finally:self.guardar_todo()

    def guardar_todo(self):
        g=self._gestor_archivos
        #con una carga fallida no se respalda: el respaldo bueno no se pisa con archivos dañados
        if self._error_carga is None:g.crear_respaldo()
        g.guardar_personas(self._controlador_persona.listar_personas())
        g.guardar_alimentos(self._controlador_alimento.listar_alimentos())
        g.guardar_reglas(self._controlador_seguimiento.listar_reglas())

    def cerrar(self):self.guardar_todo()
