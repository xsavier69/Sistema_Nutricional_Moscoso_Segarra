import os
import pickle
from excepciones.persistencia_error import PersistenciaError

class Serializador:

    def serializar(self,objeto,ruta:str)->None:
        #escribe en un temporal y lo reemplaza de golpe: un corte nunca deja el archivo a medias
        temporal=ruta+".tmp"
        try:
            os.makedirs(os.path.dirname(ruta) or ".",exist_ok=True)
            with open(temporal,"wb") as archivo:pickle.dump(objeto,archivo)
            os.replace(temporal,ruta)
        except OSError as e:
            raise PersistenciaError(ruta,str(e)) from e

    def deserializar(self,ruta:str):
        try:
            with open(ruta,"rb") as archivo:return pickle.load(archivo)
        except (OSError,pickle.UnpicklingError,EOFError) as e:
            raise PersistenciaError(ruta,"archivo dañado o ilegible") from e

    def existe_archivo(self,ruta:str)->bool:return os.path.isfile(ruta)
