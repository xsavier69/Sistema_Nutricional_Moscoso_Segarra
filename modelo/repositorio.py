from excepciones.entidad_no_encontrada_error import EntidadNoEncontradaError
from modelo.conversiones import siguiente_id

class Repositorio:
    """guarda cualquier tipo de objeto, cada uno bajo su clave"""
    def __init__(self,tipo,elementos=None,clave=lambda e:e.id):
        self.tipo=tipo     #nombre para los mensajes de error
        self.clave=clave   #por defecto se usa el id
        self._elementos={} if elementos is None else elementos   #ya llega como diccionario

    #si la clave ya existe lo reemplaza
    def guardar(self,elemento):self._elementos[self.clave(elemento)]=elemento

    def agregar(self,elemento):
        elemento.id=siguiente_id(self.listar())
        self.guardar(elemento)

    def buscar(self,clave):
        if clave not in self._elementos:raise EntidadNoEncontradaError(self.tipo,clave)
        return self._elementos[clave]

    def eliminar(self,clave):
        self.buscar(clave)
        del self._elementos[clave]

    def todos(self):return dict(self._elementos)
    def listar(self):return list(self._elementos.values())
    def filtrar(self,condicion):return list(filter(condicion,self._elementos.values()))
