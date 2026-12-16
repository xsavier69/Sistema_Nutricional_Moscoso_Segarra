import os
from datetime import date
from functools import reduce
from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.enumeraciones import TipoNutriente,CategoriaAlimento
from modelo.informacion_nutricional import InformacionNutricional
from modelo.reporte import Reporte
from modelo.conversiones import texto_fecha
from persistencia.serializador import Serializador

class ControladorReporte:
    CARPETA_REPORTES="reportes"
    MARGEN_CALORIAS=0.1        #hasta 10 % arriba o abajo está bien
    MAXIMO_SODIO_MG=2300
    MAXIMO_AZUCARES_G=50
    MINIMO_FIBRA_G=25
    PROTEINA_MINIMA_KG=1.2     #gramos de proteína por kg
    PROTEINA_MAXIMA_KG=1.6
    GRASAS_META=0.30           #parte de las calorías que vienen de grasas
    AZUCARES_MAXIMO=0.10       #máximo de azúcares
    KCAL_POR_GRAMO={TipoNutriente.PROTEINAS:4,TipoNutriente.CARBOHIDRATOS:4,TipoNutriente.GRASAS:9}

    def __init__(self,controlador_persona,controlador_alimento,controlador_seguimiento):
        self.controlador_persona=controlador_persona
        self.controlador_alimento=controlador_alimento
        self.controlador_seguimiento=controlador_seguimiento

    def ruta_exportacion(self,nombre):
        nombre=nombre.strip()
        #sin símbolos raros para que quede en la carpeta de reportes
        if not nombre or not all(map(lambda c:c.isalnum() or c in " _-",nombre)):
            raise DatoInvalidoError("nombre del archivo",nombre)
        return os.path.join(self.CARPETA_REPORTES,nombre+".dat")

    def existe_reporte(self,ruta):return os.path.exists(ruta)

    def exportar(self,reporte,ruta):
        Serializador().escribir_texto(str(reporte),ruta)   #se abre con el bloc de notas
        return os.path.abspath(ruta)

    def _persona(self,id):return self.controlador_persona.buscar_persona(id)
    def _periodo(self,desde,hasta):return f"del {texto_fecha(desde)} al {texto_fecha(hasta)}"

    def _dias(self,persona,desde,hasta):
        return sorted(set(map(lambda c:c.fecha,persona.obtener_consumos(desde,hasta))))

    def _promedio(self,persona,desde,hasta):
        """promedio por día y cuántos días hay"""
        dias=self._dias(persona,desde,hasta)
        buscar=self.controlador_alimento.buscar_alimento
        total=reduce(lambda t,d:t.sumar(persona.calcular_totales_del_dia(d,buscar)),dias,InformacionNutricional())
        return (total.escalar(1/len(dias)) if dias else total),len(dias)

    def _comparar_calorias(self,persona,calorias):
        necesarias=persona.calcular_calorias_diarias()
        if calorias>necesarias*(1+self.MARGEN_CALORIAS):
            return f"Promedia {calorias:.0f} kcal/día, sobre sus {necesarias:.0f} kcal necesarias: reduzca porciones o alimentos muy calóricos."
        if calorias<necesarias*(1-self.MARGEN_CALORIAS):
            return f"Promedia {calorias:.0f} kcal/día, bajo sus {necesarias:.0f} kcal necesarias: aumente un poco las porciones."
        return f"Promedia {calorias:.0f} kcal/día, cerca de sus {necesarias:.0f} kcal necesarias: mantenga ese consumo."

    def reporte_historial(self,id,desde,hasta,tipo):
        """consumos del periodo, tipo None son todas las comidas"""
        persona=self._persona(id)
        reporte=Reporte(f"Historial de {persona.nombre} {self._periodo(desde,hasta)}",["Fecha","Comida","Alimento","Cantidad","Calorías"])
        for c in filter(lambda c:tipo is None or c.tipo_comida==tipo,persona.obtener_consumos(desde,hasta)):
            alimento=self.controlador_alimento.buscar_alimento(c.id_alimento)
            reporte.agregar_fila([texto_fecha(c.fecha),c.tipo_comida.name,alimento.nombre,f"{c.get_cantidad_gramos():g} {alimento.unidad()}",
                                  f"{c.calcular_nutrientes(alimento).obtener(TipoNutriente.CALORIAS):.1f}"])
        if not reporte.get_filas():reporte.recomendacion="No hay consumos en el periodo: registre lo que come cada día."
        elif tipo:reporte.recomendacion=f"Solo incluye {tipo.name}: para compararlo con su requerimiento diario elija todas las comidas."
        else:
            calorias=sum(map(lambda f:float(f[-1]),reporte.get_filas()))/len(self._dias(persona,desde,hasta))
            reporte.recomendacion=self._comparar_calorias(persona,calorias)
        return reporte

    def reporte_sobre_umbral(self,id,nutriente,umbral):
        """días en que se pasa del umbral"""
        persona=self._persona(id)
        reporte=Reporte(f"Días de {persona.nombre} con {nutriente.name} sobre {umbral:g}",["Fecha",nutriente.name])
        buscar=self.controlador_alimento.buscar_alimento
        for dia in self._dias(persona,date.min,date.max):
            valor=persona.calcular_totales_del_dia(dia,buscar).obtener(nutriente)
            if valor>umbral:reporte.agregar_fila([texto_fecha(dia),f"{valor:.1f}"])
        dias=len(reporte.get_filas())
        if dias:reporte.recomendacion=(f"{dias} días superan {umbral:g} de {nutriente.name.lower()}: "
                                          "reduzca los alimentos que más lo aportan para no pasar ese límite.")
        else:reporte.recomendacion="Ningún día supera el umbral: mantenga sus hábitos."
        return reporte

    def reporte_por_categoria(self,id,desde,hasta):
        """gramos y calorías por categoría"""
        persona=self._persona(id)
        gramos={}     #gramos por categoría
        calorias={}   #calorías por categoría
        for c in persona.obtener_consumos(desde,hasta):
            alimento=self.controlador_alimento.buscar_alimento(c.id_alimento)
            categoria=alimento.categoria
            gramos[categoria]=gramos.get(categoria,0)+c.get_cantidad_gramos()
            calorias[categoria]=calorias.get(categoria,0)+c.calcular_nutrientes(alimento).obtener(TipoNutriente.CALORIAS)
        reporte=Reporte(f"Consumo por categoría de {persona.nombre} {self._periodo(desde,hasta)}",["Categoría","Gramos","Calorías"])
        for categoria in sorted(gramos,key=lambda cat:cat.name):
            reporte.agregar_fila([categoria.name,f"{gramos[categoria]:g}",f"{calorias[categoria]:.1f}"])
        if not gramos:reporte.recomendacion="No hay consumos en el periodo."
        else:
            mayor=max(calorias,key=calorias.get)
            texto=f"La mayor parte de las calorías viene de {mayor.name}."
            if mayor in (CategoriaAlimento.GRASA,CategoriaAlimento.BEBIDA,CategoriaAlimento.OTRO):texto+=" Conviene reducir esa categoría."
            vegetales=gramos.get(CategoriaAlimento.FRUTA,0)+gramos.get(CategoriaAlimento.VERDURA,0)
            if vegetales<0.2*sum(gramos.values()):texto+=" Agregue más frutas y verduras: son menos de la quinta parte de lo que come."
            reporte.recomendacion=texto
        return reporte

    def reporte_promedio(self,id,desde,hasta):
        """promedio diario de cada nutriente"""
        persona=self._persona(id)
        promedio,dias=self._promedio(persona,desde,hasta)
        reporte=Reporte(f"Promedio diario de {persona.nombre} ({dias} días con consumos)",["Nutriente","Promedio diario"])
        for n in TipoNutriente:reporte.agregar_fila([n.name,f"{promedio.obtener(n):.1f}"])
        if not dias:reporte.recomendacion="No hay consumos en el periodo."
        else:
            texto=self._comparar_calorias(persona,promedio.obtener(TipoNutriente.CALORIAS))
            if promedio.obtener(TipoNutriente.SODIO)>self.MAXIMO_SODIO_MG:texto+=f" El sodio pasa de {self.MAXIMO_SODIO_MG} mg: use menos sal."
            if promedio.obtener(TipoNutriente.AZUCARES)>self.MAXIMO_AZUCARES_G:texto+=f" Los azúcares pasan de {self.MAXIMO_AZUCARES_G} g: evite dulces y gaseosas."
            if promedio.obtener(TipoNutriente.FIBRA)<self.MINIMO_FIBRA_G:texto+=f" La fibra no llega a {self.MINIMO_FIBRA_G} g: coma más legumbres, frutas y verduras."
            reporte.recomendacion=texto
        return reporte

    def reporte_cumplimiento(self,desde,hasta):
        """objetivos de todos y si se cumplen"""
        reporte=Reporte(f"Cumplimiento de objetivos {self._periodo(desde,hasta)}",["Persona","Objetivo","Cumple","Cumplimiento %"])
        buscar=self.controlador_alimento.buscar_alimento
        for persona in self.controlador_persona.listar_personas():
            for objetivo,cumple in self.controlador_seguimiento.evaluar_objetivos(persona.id,desde,hasta).items():
                porcentaje=objetivo.calcular_cumplimiento(persona,desde,hasta,buscar)
                reporte.agregar_fila([persona.nombre,objetivo,"Sí" if cumple else "No",f"{porcentaje:.0f}"])
        fallan=len(list(filter(lambda f:f[2]=="No",reporte.get_filas())))
        if fallan:reporte.recomendacion=(f"{fallan} de {len(reporte.get_filas())} objetivos no se cumplen: "
                                            "revise las alertas de esas personas y ajuste su alimentación.")
        else:reporte.recomendacion="Todos los objetivos se cumplen." if reporte.get_filas() else "No hay objetivos registrados."
        return reporte

    def reporte_imc(self,id,desde,hasta):
        """peso e IMC en el tiempo"""
        persona=self._persona(id)
        reporte=Reporte(f"Evolución de peso e IMC de {persona.nombre} {self._periodo(desde,hasta)}",
                        ["Fecha","Peso kg","IMC","Rango"])
        imcs=[]
        for fecha,peso in persona.get_historial_peso().items():
            if desde<=fecha<=hasta:
                imcs.append(persona.calcular_imc(peso))
                reporte.agregar_fila([texto_fecha(fecha),f"{peso:g}",f"{imcs[-1]:.1f}",persona.clasificar_imc(imcs[-1])])
        calorias=persona.calcular_calorias_diarias()
        if not imcs:texto="No hay pesos registrados en el periodo: registre su peso cada semana."
        elif imcs[-1]>=25:
            texto=(f"El IMC está en {persona.clasificar_imc(imcs[-1]).lower()}{' y sube' if imcs[-1]>imcs[0] else ''}. "
                   f"Haga un déficit de 350–500 kcal/día: entre {calorias-500:.0f} y {calorias-350:.0f} kcal diarias.")
        elif imcs[-1]<18.5 or (imcs[-1]<imcs[0] and imcs[-1]<20):
            texto=(f"El IMC {'está en bajo peso' if imcs[-1]<18.5 else 'baja hacia bajo peso'}. Suba a unas {calorias+300:.0f} kcal/día "
                   "con comidas de alta densidad energética: frutos secos, aguacate, cereales integrales y lácteos enteros.")
        else:texto=f"El IMC está en rango normal: mantenga unas {calorias:.0f} kcal/día."
        reporte.recomendacion=texto
        return reporte

    def reporte_macronutrientes(self,id,desde,hasta):
        """proteínas, carbohidratos y grasas contra la meta"""
        persona=self._persona(id)
        peso=persona.get_peso_actual_kg()
        promedio,dias=self._promedio(persona,desde,hasta)
        reales={}
        for n,kcal in self.KCAL_POR_GRAMO.items():reales[n]=promedio.obtener(n)*kcal
        total_real=sum(reales.values()) or 1
        necesarias=persona.calcular_calorias_diarias()
        metas={TipoNutriente.PROTEINAS:(self.PROTEINA_MINIMA_KG+self.PROTEINA_MAXIMA_KG)/2*peso*4,TipoNutriente.GRASAS:necesarias*self.GRASAS_META}
        metas[TipoNutriente.CARBOHIDRATOS]=necesarias-metas[TipoNutriente.PROTEINAS]-metas[TipoNutriente.GRASAS]
        reporte=Reporte(f"Balance de macronutrientes de {persona.nombre} ({peso:g} kg) {self._periodo(desde,hasta)}",
                        ["Macronutriente","Gramos/día","% real","Meta g/día","% meta"])
        for n,kcal in self.KCAL_POR_GRAMO.items():
            reporte.agregar_fila([n.name,f"{promedio.obtener(n):.0f}",f"{100*reales[n]/total_real:.0f}",
                                  f"{metas[n]/kcal:.0f}",f"{100*metas[n]/necesarias:.0f}"])

        if not dias:texto="No hay consumos en el periodo."
        else:
            texto=""
            proteina=promedio.obtener(TipoNutriente.PROTEINAS)
            if proteina<self.PROTEINA_MINIMA_KG*peso:
                texto+=(f"La proteína ({proteina:.0f} g/día) está bajo {self.PROTEINA_MINIMA_KG:g}–{self.PROTEINA_MAXIMA_KG:g} g por kg "
                        f"({self.PROTEINA_MINIMA_KG*peso:.0f}–{self.PROTEINA_MAXIMA_KG*peso:.0f} g): aumente unos "
                        f"{metas[TipoNutriente.PROTEINAS]/4-proteina:.0f} g diarios con {self._altos_en_proteina(persona,desde,hasta)}. ")
            if 100*reales[TipoNutriente.GRASAS]/total_real>100*self.GRASAS_META+5:
                texto+="Las grasas pasan de su meta: redúzcalas para ajustar las calorías. "
            if promedio.obtener(TipoNutriente.AZUCARES)*4>self.AZUCARES_MAXIMO*necesarias:
                texto+="Los carbohidratos simples (azúcares) pasan del 10 % de sus calorías: redúzcalos. "
            texto=texto.strip() or "La distribución de macronutrientes está dentro de la meta."
        reporte.recomendacion=texto
        return reporte

    def _altos_en_proteina(self,persona,desde,hasta):
        """hasta 3 alimentos ya comidos con bastante proteína"""
        alimentos={}
        for c in persona.obtener_consumos(desde,hasta):
            alimento=self.controlador_alimento.buscar_alimento(c.id_alimento)
            proteina=alimento.obtener_info_por_100g().obtener(TipoNutriente.PROTEINAS)
            if proteina>=10:alimentos[alimento.nombre]=proteina
        mejores=sorted(alimentos,key=alimentos.get,reverse=True)[:3]
        return "alimentos de su historial como "+", ".join(mejores) if mejores else "carnes, huevos, lácteos o legumbres"
