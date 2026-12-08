import os
from excepciones.persistencia_error import PersistenciaError
from persistencia.serializador import Serializador

class GestorArchivos:
    PERSONAS="personas.dat"
    ALIMENTOS="alimentos.dat"
    REGLAS="reglas.dat"
    SUFIJO_RESPALDO="_respaldo.dat"

    def __init__(self,carpeta_datos="datos"):
        self._carpeta_datos=carpeta_datos
        self._serializador=Serializador()

    def _ruta(self,nombre):return os.path.join(self._carpeta_datos,nombre)
    def _ruta_respaldo(self,nombre):return self._ruta(nombre.replace(".dat",self.SUFIJO_RESPALDO))
    def _archivos(self):return (self.PERSONAS,self.ALIMENTOS,self.REGLAS)

    def _guardar(self,nombre,lista):self._serializador.serializar(list(lista),self._ruta(nombre))
    def _cargar(self,nombre):
        #sin archivo todavía no es un error: el sistema arranca vacío
        ruta=self._ruta(nombre)
        return self._serializador.deserializar(ruta) if self._serializador.existe_archivo(ruta) else []

    def guardar_personas(self,personas):self._guardar(self.PERSONAS,personas)
    def cargar_personas(self):return self._cargar(self.PERSONAS)
    def guardar_alimentos(self,alimentos):self._guardar(self.ALIMENTOS,alimentos)
    def cargar_alimentos(self):return self._cargar(self.ALIMENTOS)
    def guardar_reglas(self,reglas):self._guardar(self.REGLAS,reglas)
    def cargar_reglas(self):return self._cargar(self.REGLAS)

    def _copiar(self,origen,destino):
        self._serializador.serializar(self._serializador.deserializar(origen),destino)

    def crear_respaldo(self):
        """Copia los .dat actuales a sus archivos de respaldo."""
        for nombre in filter(lambda n:self._serializador.existe_archivo(self._ruta(n)),self._archivos()):
            self._copiar(self._ruta(nombre),self._ruta_respaldo(nombre))

    def restaurar_respaldo(self):
        """Recupera los .dat desde sus respaldos."""
        respaldos=list(filter(lambda n:self._serializador.existe_archivo(self._ruta_respaldo(n)),self._archivos()))
        if not respaldos:raise PersistenciaError(self._carpeta_datos,"no hay respaldo para restaurar")
        for nombre in respaldos:self._copiar(self._ruta_respaldo(nombre),self._ruta(nombre))

    def hay_datos(self):
        return any(map(lambda n:self._serializador.existe_archivo(self._ruta(n)),self._archivos()))
