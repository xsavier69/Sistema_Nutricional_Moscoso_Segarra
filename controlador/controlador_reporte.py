from datetime import date
from functools import reduce
from modelo.enumeraciones import TipoComida,TipoNutriente
from modelo.informacion_nutricional import InformacionNutricional
from modelo.reporte import Reporte
from controlador.controlador_persona import ControladorPersona
from controlador.controlador_alimento import ControladorAlimento
from controlador.controlador_seguimiento import ControladorSeguimiento

class ControladorReporte:
    def __init__(self,controlador_persona:ControladorPersona,controlador_alimento:ControladorAlimento,controlador_seguimiento:ControladorSeguimiento):
        self._controlador_persona=controlador_persona
        self._controlador_alimento=controlador_alimento
        self._controlador_seguimiento=controlador_seguimiento

    def _dias(self,persona,desde,hasta):
        return sorted({c.get_fecha() for c in persona.obtener_consumos(desde,hasta)})

    def reporte_historial(self,id:str,desde:date,hasta:date,tipo:TipoComida|None)->Reporte:
        """Filtro: consumos del periodo, de un tipo de comida o de todos (tipo None)."""
        persona=self._controlador_persona.buscar_persona(id)
        reporte=Reporte(f"Historial de {persona.get_nombre()} del {desde} al {hasta}",["Fecha","Comida","Alimento","Gramos","Calorías"])
        for c in filter(lambda c:tipo is None or c.get_tipo_comida()==tipo,persona.obtener_consumos(desde,hasta)):
            alimento=self._controlador_alimento.buscar_alimento(c.get_id_alimento())
            reporte.agregar_fila([c.get_fecha(),c.get_tipo_comida().name,alimento.get_nombre(),f"{c.get_cantidad_gramos():g}",
                                  f"{c.calcular_nutrientes(alimento).obtener(TipoNutriente.CALORIAS):.1f}"])
        return reporte

    def reporte_sobre_umbral(self,id:str,nutriente:TipoNutriente,umbral:float)->Reporte:
        """Filtro: días en que el total del nutriente supera el umbral."""
        persona=self._controlador_persona.buscar_persona(id)
        reporte=Reporte(f"Días de {persona.get_nombre()} con {nutriente.name} sobre {umbral:g}",["Fecha",nutriente.name])
        buscar=self._controlador_alimento.buscar_alimento
        for dia in self._dias(persona,date.min,date.max):
            valor=persona.calcular_totales_del_dia(dia,buscar).obtener(nutriente)
            if valor>umbral:reporte.agregar_fila([dia,f"{valor:.1f}"])
        return reporte

    def reporte_por_categoria(self,id:str,desde:date,hasta:date)->Reporte:
        """Agrupación: gramos y calorías consumidos por categoría de alimento."""
        persona=self._controlador_persona.buscar_persona(id)
        grupos={}   #categoria -> [gramos, calorias]
        for c in persona.obtener_consumos(desde,hasta):
            alimento=self._controlador_alimento.buscar_alimento(c.get_id_alimento())
            gramos,calorias=grupos.get(alimento.get_categoria(),[0,0])
            grupos[alimento.get_categoria()]=[gramos+c.get_cantidad_gramos(),calorias+c.calcular_nutrientes(alimento).obtener(TipoNutriente.CALORIAS)]
        reporte=Reporte(f"Consumo por categoría de {persona.get_nombre()} del {desde} al {hasta}",["Categoría","Gramos","Calorías"])
        for categoria,(gramos,calorias) in sorted(grupos.items(),key=lambda par:par[0].name):
            reporte.agregar_fila([categoria.name,f"{gramos:g}",f"{calorias:.1f}"])
        return reporte

    def reporte_promedio(self,id:str,desde:date,hasta:date)->Reporte:
        """Valor calculado: promedio diario de cada nutriente en los días con consumos."""
        persona=self._controlador_persona.buscar_persona(id)
        dias=self._dias(persona,desde,hasta)
        buscar=self._controlador_alimento.buscar_alimento
        total=reduce(lambda t,d:t.sumar(persona.calcular_totales_del_dia(d,buscar)),dias,InformacionNutricional())
        promedio=total.escalar(1/len(dias)) if dias else total
        reporte=Reporte(f"Promedio diario de {persona.get_nombre()} ({len(dias)} días con consumos)",["Nutriente","Promedio diario"])
        for n in TipoNutriente:reporte.agregar_fila([n.name,f"{promedio.obtener(n):.1f}"])
        return reporte

    def reporte_cumplimiento(self,desde:date,hasta:date)->Reporte:
        """Combinado: objetivos de todas las personas, si se cumplen y su porcentaje."""
        reporte=Reporte(f"Cumplimiento de objetivos del {desde} al {hasta}",["Persona","Objetivo","Cumple","Cumplimiento %"])
        buscar=self._controlador_alimento.buscar_alimento
        for persona in self._controlador_persona.listar_personas():
            for objetivo,cumple in self._controlador_seguimiento.evaluar_objetivos(persona.get_id(),desde,hasta).items():
                porcentaje=objetivo.calcular_cumplimiento(persona,desde,hasta,buscar)
                reporte.agregar_fila([persona.get_nombre(),objetivo,"Sí" if cumple else "No",f"{porcentaje:.0f}"])
        return reporte
