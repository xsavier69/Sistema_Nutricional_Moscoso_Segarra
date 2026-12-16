from datetime import date
from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.receta import Receta

class ControladorAlimento:
    def __init__(self,controlador_persona,repositorio):
        self.controlador_persona=controlador_persona
        self.repositorio=repositorio

    def _validar_nombre_unico(self,alimento,alimentos):
        if any(map(lambda a:a.nombre.lower()==alimento.nombre.lower(),alimentos)):
            raise DatoInvalidoError("nombre",f"{alimento.nombre} (ya existe)")

    def registrar_alimento(self,alimento):
        alimento.validar()
        self._validar_nombre_unico(alimento,self.repositorio.listar())
        self.repositorio.agregar(alimento)

    def modificar_alimento(self,alimento):
        alimento.validar()
        anterior=self.buscar_alimento(alimento.id)
        self._validar_nombre_unico(alimento,self.repositorio.filtrar(lambda a:a is not anterior))
        self.repositorio.guardar(alimento)

    def eliminar_alimento(self,id):
        alimento=self.buscar_alimento(id)
        if self.alimento_esta_en_uso(id):raise DatoInvalidoError("alimento",f"{alimento.nombre} (está en uso en consumos)")
        #si borras un ingrediente la receta ya no se puede modificar
        for receta in self.repositorio.filtrar(lambda a:isinstance(a,Receta)):
            if id in receta.get_ingredientes():
                raise DatoInvalidoError("alimento",f"{alimento.nombre} (es ingrediente de {receta.nombre})")
        self.repositorio.eliminar(id)

    def buscar_alimento(self,id):
        return self.repositorio.buscar(id)

    def buscar_por_nombre(self,texto):
        return self.repositorio.filtrar(lambda a:texto.strip().lower() in a.nombre.lower())
    def listar_alimentos(self):return self.repositorio.listar()
    def listar_por_categoria(self,categoria):
        return self.repositorio.filtrar(lambda a:a.categoria==categoria)

    def alimento_esta_en_uso(self,id_alimento):
        for persona in self.controlador_persona.listar_personas():
            for consumo in persona.obtener_consumos(date.min,date.max):
                if consumo.id_alimento==id_alimento:return True
        return False
