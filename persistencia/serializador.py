import os
import pickle
from excepciones.persistencia_error import PersistenciaError

class Serializador:

    def serializar(self,objeto,ruta):
        #escribe en un temporal y lo reemplaza de golpe: un corte nunca deja el archivo a medias
        temporal=ruta+".tmp"
        try:
            os.makedirs(os.path.dirname(ruta) or ".",exist_ok=True)
            with open(temporal,"wb") as archivo:pickle.dump(objeto,archivo)
            os.replace(temporal,ruta)
        except OSError as e:
            raise PersistenciaError(ruta,str(e))

    def deserializar(self,ruta):
        try:
            with open(ruta,"rb") as archivo:return pickle.load(archivo)
        except (OSError,pickle.UnpicklingError,EOFError):
            raise PersistenciaError(ruta,"archivo dañado o ilegible")

    def escribir_texto(self,texto,ruta):
        try:
            os.makedirs(os.path.dirname(ruta) or ".",exist_ok=True)
            with open(ruta,"w",encoding="utf-8") as archivo:archivo.write(texto)
        except OSError as e:
            raise PersistenciaError(ruta,str(e))

    def existe_archivo(self,ruta):return os.path.isfile(ruta)
