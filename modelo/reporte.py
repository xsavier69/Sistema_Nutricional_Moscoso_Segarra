from excepciones.dato_invalido_error import DatoInvalidoError
from persistencia.serializador import Serializador

class Reporte:
    def __init__(self,titulo,encabezados):
        self._titulo=titulo
        self._encabezados=list(encabezados)
        self._filas=[]
        self._recomendacion=""

    def get_titulo(self):return self._titulo
    def get_encabezados(self):return list(self._encabezados)
    def get_filas(self):return list(self._filas)
    def get_recomendacion(self):return self._recomendacion
    def set_recomendacion(self,texto):self._recomendacion=texto

    def agregar_fila(self,valores):
        if len(valores)!=len(self._encabezados):raise DatoInvalidoError("fila",str(valores))
        self._filas.append(list(map(str,valores)))

    def exportar_dat(self,ruta):Serializador().escribir_texto(str(self),ruta)   #texto: se abre con el Bloc de notas

    def __str__(self):
        texto=self._titulo+"\n"+" | ".join(self._encabezados)
        for fila in self._filas:texto+="\n"+" | ".join(fila)
        if not self._filas:texto+="\n(sin datos)"
        if self._recomendacion:texto+="\n\nRecomendación: "+self._recomendacion
        return texto
