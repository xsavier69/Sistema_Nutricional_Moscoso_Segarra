from datetime import date
from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.conversiones import siguiente_id,buscar_por_id
from modelo.receta import Receta

class ControladorAlimento:
    def __init__(self,controlador_persona,alimentos):
        self.controlador_persona=controlador_persona
        self._alimentos=alimentos

    def _validar_nombre_unico(self,alimento,alimentos):
        if any(map(lambda a:a.nombre.lower()==alimento.nombre.lower(),alimentos)):
            raise DatoInvalidoError("nombre",f"{alimento.nombre} (ya existe)")

    def registrar_alimento(self,alimento):
        alimento.validar()
        self._validar_nombre_unico(alimento,self._alimentos)
        alimento.id=siguiente_id(self._alimentos)
        self._alimentos.append(alimento)

    def modificar_alimento(self,alimento):
        alimento.validar()
        anterior=self.buscar_alimento(alimento.id)
        self._validar_nombre_unico(alimento,list(filter(lambda a:a is not anterior,self._alimentos)))
        self._alimentos[self._alimentos.index(anterior)]=alimento

    def eliminar_alimento(self,id):
        alimento=self.buscar_alimento(id)
        if self.alimento_esta_en_uso(id):raise DatoInvalidoError("alimento",f"{alimento.nombre} (está en uso en consumos)")
        #una receta guarda los ids de sus ingredientes: si uno desaparece, la receta ya no se puede modificar
        for receta in filter(lambda a:isinstance(a,Receta),self._alimentos):
            if id in receta.get_ingredientes():
                raise DatoInvalidoError("alimento",f"{alimento.nombre} (es ingrediente de {receta.nombre})")
        self._alimentos.remove(alimento)

    def buscar_alimento(self,id):
        return buscar_por_id(self._alimentos,id,"alimento")

    def buscar_por_nombre(self,texto):
        return list(filter(lambda a:texto.strip().lower() in a.nombre.lower(),self._alimentos))
    def listar_alimentos(self):return list(self._alimentos)
    def listar_por_categoria(self,categoria):
        return list(filter(lambda a:a.categoria==categoria,self._alimentos))

    def alimento_esta_en_uso(self,id_alimento):
        for persona in self.controlador_persona.listar_personas():
            for consumo in persona.obtener_consumos(date.min,date.max):
                if consumo.id_alimento==id_alimento:return True
        return False
