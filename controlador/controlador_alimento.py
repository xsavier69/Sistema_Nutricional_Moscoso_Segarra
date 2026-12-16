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
        if isinstance(anterior,Receta) and not isinstance(alimento,Receta):
            raise DatoInvalidoError("alimento","es una receta, modifíquela en Recetas")
        if self._contiene(alimento,alimento.id):
            raise DatoInvalidoError("ingrediente","una receta no puede contenerse a sí misma")
        self._validar_nombre_unico(alimento,self.repositorio.filtrar(lambda a:a is not anterior))
        self.repositorio.guardar(alimento)
        self._actualizar_recetas(alimento)

    def _contiene(self,alimento,id):
        #también cuenta si viene dentro de otra receta
        if not isinstance(alimento,Receta):return False
        for ingrediente in alimento.get_ingredientes():
            if ingrediente==id or self._contiene(self.buscar_alimento(ingrediente),id):return True
        return False

    def _actualizar_recetas(self,alimento):
        #las recetas que lo usan vuelven a calcular sus nutrientes
        for receta in self.listar_recetas():
            if alimento.id in receta.get_ingredientes():
                receta.actualizar_ingrediente(alimento)
                self._actualizar_recetas(receta)

    def eliminar_alimento(self,id):
        alimento=self.buscar_alimento(id)
        if self.alimento_esta_en_uso(id):raise DatoInvalidoError("alimento",f"{alimento.nombre} (está en uso en consumos)")
        #si borras un ingrediente la receta ya no se puede modificar
        for receta in self.listar_recetas():
            if id in receta.get_ingredientes():
                raise DatoInvalidoError("alimento",f"{alimento.nombre} (es ingrediente de {receta.nombre})")
        self.repositorio.eliminar(id)

    def buscar_alimento(self,id):
        return self.repositorio.buscar(id)

    def buscar_por_nombre(self,texto,categoria=None):
        alimentos=self.listar_por_categoria(categoria) if categoria else self.listar_alimentos()
        return list(filter(lambda a:texto.strip().lower() in a.nombre.lower(),alimentos))
    def listar_recetas(self):return self.repositorio.filtrar(lambda a:isinstance(a,Receta))
    def obtener_todos(self):return self.repositorio.todos()
    def listar_alimentos(self):return self.repositorio.listar()
    def listar_por_categoria(self,categoria):
        return self.repositorio.filtrar(lambda a:a.categoria==categoria)

    def alimento_esta_en_uso(self,id_alimento):
        for persona in self.controlador_persona.listar_personas():
            for consumo in persona.obtener_consumos(date.min,date.max):
                if consumo.id_alimento==id_alimento:return True
        return False
