from datetime import date
from excepciones.dato_invalido_error import DatoInvalidoError
from excepciones.entidad_no_encontrada_error import EntidadNoEncontradaError
from modelo.conversiones import siguiente_id

class ControladorAlimento:
    def __init__(self,controlador_persona,alimentos):
        self._controlador_persona=controlador_persona
        self._alimentos=alimentos

    def registrar_alimento(self,alimento):
        alimento.validar()
        alimento.set_id(siguiente_id(self._alimentos))
        self._alimentos.append(alimento)

    def modificar_alimento(self,alimento):
        alimento.validar()
        anterior=self.buscar_alimento(alimento.get_id())
        self._alimentos[self._alimentos.index(anterior)]=alimento

    def eliminar_alimento(self,id):
        alimento=self.buscar_alimento(id)
        if self.alimento_esta_en_uso(id):raise DatoInvalidoError("alimento",f"{id} (está en uso en consumos)")
        self._alimentos.remove(alimento)

    def buscar_alimento(self,id):
        for alimento in self._alimentos:
            if alimento.get_id()==id:return alimento
        raise EntidadNoEncontradaError("alimento",id)

    def buscar_por_nombre(self,texto):
        return list(filter(lambda a:texto.strip().lower() in a.get_nombre().lower(),self._alimentos))
    def listar_alimentos(self):return list(self._alimentos)
    def listar_por_categoria(self,categoria):
        return list(filter(lambda a:a.get_categoria()==categoria,self._alimentos))

    def alimento_esta_en_uso(self,id_alimento):
        for persona in self._controlador_persona.listar_personas():
            for consumo in persona.obtener_consumos(date.min,date.max):
                if consumo.get_id_alimento()==id_alimento:return True
        return False
