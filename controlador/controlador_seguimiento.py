from excepciones.dato_invalido_error import DatoInvalidoError
from excepciones.entidad_no_encontrada_error import EntidadNoEncontradaError
from modelo.conversiones import siguiente_id

class ControladorSeguimiento:
    def __init__(self,controlador_persona,controlador_alimento,repositorio):
        self.controlador_persona=controlador_persona
        self.controlador_alimento=controlador_alimento
        self.repositorio=repositorio

    def agregar_objetivo(self,id,objetivo):
        persona=self.controlador_persona.buscar_persona(id)
        objetivo.validar_para(persona)
        objetivo.id=siguiente_id(persona.get_objetivos())
        #las reglas salen de los datos de la persona, se guarda solo si todas valen
        reglas=objetivo.generar_reglas(persona)
        for regla in reglas:regla.validar()
        persona.agregar_objetivo(objetivo)
        for regla in reglas:self.repositorio.guardar(regla)

    def eliminar_objetivo(self,id,id_objetivo):
        persona=self.controlador_persona.buscar_persona(id)
        if not any(map(lambda o:o.id==id_objetivo,persona.get_objetivos())):
            raise EntidadNoEncontradaError("objetivo",id_objetivo)
        persona.eliminar_objetivo(id_objetivo)
        self.eliminar_reglas_de(id,id_objetivo)

    def eliminar_reglas_de(self,id_persona,id_objetivo=None):
        """borra las reglas de la persona o solo las de un objetivo"""
        for regla in self.repositorio.filtrar(lambda r:r.id_persona==id_persona and id_objetivo in (None,r.id_objetivo)):
            self.repositorio.eliminar(self.repositorio.clave(regla))

    def evaluar_objetivos(self,id,desde,hasta):
        persona=self.controlador_persona.buscar_persona(id)
        buscar=self.controlador_alimento.buscar_alimento
        resultados={}
        for objetivo in persona.get_objetivos():resultados[objetivo]=objetivo.evaluar(persona,desde,hasta,buscar)
        return resultados

    def detectar_alertas(self,id,fecha):
        persona=self.controlador_persona.buscar_persona(id)
        buscar=self.controlador_alimento.buscar_alimento
        reglas=self.repositorio.filtrar(lambda r:r.aplica_a(persona,fecha))
        alertas=list(filter(None,map(lambda r:r.evaluar(persona,fecha,buscar),reglas)))
        persona.eliminar_alertas(fecha)   #lo de esa fecha se reemplaza por lo actual
        for alerta in alertas:persona.agregar_alerta(alerta)
        return alertas

    def obtener_historial_alertas(self,id):
        persona=self.controlador_persona.buscar_persona(id)
        #se vuelve a comprobar cada fecha, por si se corrigió un consumo
        for fecha in set(map(lambda a:a.fecha,persona.get_alertas())):self.detectar_alertas(id,fecha)
        return persona.get_alertas()

    def agregar_regla(self,regla):
        regla.validar()
        if self.repositorio.filtrar(lambda r:r.nombre==regla.nombre):
            raise DatoInvalidoError("nombre",f"{regla.nombre} (ya existe)")
        self.repositorio.guardar(regla)

    def eliminar_regla(self,nombre):
        self.repositorio.eliminar(self.repositorio.clave(self.buscar_regla(nombre)))

    def buscar_regla(self,nombre):
        reglas=self.repositorio.filtrar(lambda r:r.nombre==nombre)
        if not reglas:raise EntidadNoEncontradaError("regla",nombre)
        return reglas[0]

    def calcular_cumplimiento(self,id,objetivo,desde,hasta):
        persona=self.controlador_persona.buscar_persona(id)
        return objetivo.calcular_cumplimiento(persona,desde,hasta,self.controlador_alimento.buscar_alimento)

    def obtener_todos(self):return self.repositorio.todos()
    def listar_reglas(self):return self.repositorio.listar()
