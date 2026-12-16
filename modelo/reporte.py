from excepciones.dato_invalido_error import DatoInvalidoError
from persistencia.serializador import Serializador

class Reporte:
    def __init__(self,titulo,encabezados):
        self.titulo=titulo
        self.encabezados=list(encabezados)
        self._filas=[]
        self.recomendacion=""

    def get_filas(self):return list(self._filas)

    def agregar_fila(self,valores):
        if len(valores)!=len(self.encabezados):raise DatoInvalidoError("fila",str(valores))
        self._filas.append(list(map(str,valores)))

    def exportar_dat(self,ruta):Serializador().escribir_texto(str(self),ruta)   #texto: se abre con el Bloc de notas

    def __str__(self):
        texto=self.titulo+"\n"+" | ".join(self.encabezados)
        for fila in self._filas:texto+="\n"+" | ".join(fila)
        if not self._filas:texto+="\n(sin datos)"
        if self.recomendacion:texto+="\n\nRecomendación: "+self.recomendacion
        return texto
