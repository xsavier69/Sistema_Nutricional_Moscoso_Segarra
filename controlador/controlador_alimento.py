from datetime import date
from excepciones.dato_invalido_error import DatoInvalidoError
from excepciones.entidad_no_encontrada_error import EntidadNoEncontradaError
from modelo.alimento import Alimento
from modelo.enumeraciones import CategoriaAlimento
from controlador.controlador_persona import ControladorPersona

class ControladorAlimento:
    def __init__(self,controlador_persona:ControladorPersona,alimentos:list[Alimento]):
        self._controlador_persona=controlador_persona
        self._alimentos=alimentos

    def registrar_alimento(self,alimento:Alimento)->None:
        alimento.validar()
        if any(map(lambda a:a.get_id()==alimento.get_id(),self._alimentos)):
            raise DatoInvalidoError("id",f"{alimento.get_id()} (ya existe)")
        self._alimentos.append(alimento)

    def modificar_alimento(self,alimento:Alimento)->None:
        alimento.validar()
        anterior=self.buscar_alimento(alimento.get_id())
        self._alimentos[self._alimentos.index(anterior)]=alimento

    def eliminar_alimento(self,id:str)->None:
        alimento=self.buscar_alimento(id)
        if self.alimento_esta_en_uso(id):raise DatoInvalidoError("alimento",f"{id} (está en uso en consumos)")
        self._alimentos.remove(alimento)

    def buscar_alimento(self,id:str)->Alimento:
        alimento=next(filter(lambda a:a.get_id()==id,self._alimentos),None)
        if alimento is None:raise EntidadNoEncontradaError("alimento",id)
        return alimento

    def buscar_por_nombre(self,texto:str)->list[Alimento]:
        return list(filter(lambda a:texto.strip().lower() in a.get_nombre().lower(),self._alimentos))
    def listar_alimentos(self)->list[Alimento]:return list(self._alimentos)
    def listar_por_categoria(self,categoria:CategoriaAlimento)->list[Alimento]:
        return list(filter(lambda a:a.get_categoria()==categoria,self._alimentos))

    def alimento_esta_en_uso(self,id_alimento:str)->bool:
        return any(map(lambda c:c.get_id_alimento()==id_alimento,
                       (c for p in self._controlador_persona.listar_personas() for c in p.obtener_consumos(date.min,date.max))))
