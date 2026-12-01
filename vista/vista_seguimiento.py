import os
from excepciones.nutricion_error import NutricionError
from modelo.enumeraciones import TipoComida,TipoNutriente,TipoRegla
from modelo.consumo import Consumo
from modelo.objetivo_nutricional import ObjetivoNutricional
from modelo.objetivo_peso import ObjetivoPeso
from modelo.regla_de_alerta import ReglaDeAlerta
from modelo.reporte import Reporte
from vista.vista import Vista

class VistaSeguimiento(Vista):
    OPCIONES=((21,"Agregar objetivo"),(22,"Eliminar objetivo"),(23,"Evaluar objetivos"),(24,"Detectar alertas del día"),
              (25,"Agregar regla de alerta"),(26,"Eliminar regla de alerta"),(27,"Listar reglas de alerta"),
              (28,"Reporte: historial de consumos"),(29,"Reporte: días sobre un umbral"),(30,"Reporte: consumo por categoría"),
              (31,"Reporte: promedio diario"),(32,"Reporte: cumplimiento de objetivos (todas las personas)"))
    CARPETA_REPORTES="reportes"

    def mostrar(self)->None:
        activo=True
        while activo:
            opcion=self._leer_opcion("Seguimiento y reportes",self._permitidas(self.OPCIONES))
            cs=self._principal.get_controlador_seguimiento()
            try:
                match opcion:
                    case 0:activo=False
                    case 21:self.pedir_datos_objetivo()
                    case 22:
                        cs.eliminar_objetivo(self._elegir_persona(),self._leer_texto("Id del objetivo"))
                        self.mostrar_mensaje("Objetivo eliminado.")
                    case 23:
                        id=self._elegir_persona()
                        self.mostrar_evaluacion(cs.evaluar_objetivos(id,self._leer_fecha("Desde"),self._leer_fecha("Hasta")))
                    case 24:
                        id=self._elegir_persona()
                        self.mostrar_alertas(cs.detectar_alertas(id,self._leer_fecha("Fecha")))
                    case 25:
                        cs.agregar_regla(self.pedir_datos_regla())
                        self.mostrar_mensaje("Regla agregada.")
                    case 26:
                        cs.eliminar_regla(self._leer_texto("Nombre de la regla"))
                        self.mostrar_mensaje("Regla eliminada.")
                    case 27:self._mostrar_lista(cs.listar_reglas())
                    case 28|29|30|31|32:self.mostrar_reporte(self.pedir_parametros(opcion))
            except NutricionError as e:self.mostrar_error(e)

    def pedir_datos_objetivo(self)->None:
        id=self._elegir_persona()
        persona=self._principal.get_controlador_persona().buscar_persona(id)
        existentes=list(map(lambda o:o.get_id(),persona.get_objetivos()))
        o=ObjetivoNutricional()
        tipo=self._pedir_campo("Tipo de objetivo (1 Nutricional, 2 Peso)",lambda v:self._validar_opcion(v,[1,2]))
        id_objetivo=self._pedir_campo("Id del objetivo",lambda v:self._no_repetido(o.validar_id(v),existentes,"id"))
        inicio=self._leer_fecha("Fecha de inicio")
        fin=self._pedir_campo("Fecha de fin (AAAA-MM-DD)",lambda v:o.validar_fecha_fin(v,inicio))
        match tipo:
            case 1:
                nutriente=self._pedir_campo(f"Nutriente ({self._lista_enum(TipoNutriente)})",o.validar_nutriente)
                minimo=self._pedir_campo("Valor mínimo diario",o.validar_valor_minimo)
                maximo=self._pedir_campo("Valor máximo diario",lambda v:o.validar_valor_maximo(v,minimo))
                objetivo=ObjetivoNutricional(id_objetivo,inicio,fin,nutriente,minimo,maximo)
            case 2:
                op=ObjetivoPeso()
                meta=self._pedir_campo("Peso meta (kg)",op.validar_peso_meta_kg)
                tolerancia=self._pedir_campo("Tolerancia (kg)",op.validar_tolerancia_kg)
                objetivo=ObjetivoPeso(id_objetivo,inicio,fin,meta,tolerancia)
        self._principal.get_controlador_seguimiento().agregar_objetivo(id,objetivo)
        self.mostrar_mensaje("Objetivo agregado.")

    def mostrar_evaluacion(self,resultados:dict)->None:
        self._mostrar_lista(list(map(lambda par:f"{par[0]} -> {'cumple' if par[1] else 'no cumple'}",resultados.items())))

    def pedir_datos_regla(self)->ReglaDeAlerta:
        r=ReglaDeAlerta()
        existentes=list(map(lambda x:x.get_nombre(),self._principal.get_controlador_seguimiento().listar_reglas()))
        nombre=self._pedir_campo("Nombre de la regla",lambda v:self._no_repetido(r.validar_nombre(v),existentes,"nombre"))
        tipo=self._pedir_campo(f"Tipo ({self._lista_enum(TipoRegla)})",r.validar_tipo)
        nutriente=self._pedir_campo(f"Nutriente ({self._lista_enum(TipoNutriente)})",r.validar_nutriente) if r.usa_nutriente(tipo) else None
        limite=self._pedir_campo("Límite",r.validar_limite)
        gravedad=self._pedir_campo(f"Gravedad ({r.GRAVEDAD_MINIMA}-{r.GRAVEDAD_MAXIMA})",r.validar_gravedad)
        return ReglaDeAlerta(nombre,tipo,nutriente,limite,gravedad)

    def mostrar_alertas(self,alertas:list)->None:self._mostrar_lista(alertas)

    def pedir_parametros(self,opcion:int)->Reporte:
        """Pide solo los datos que necesita el reporte elegido y lo genera."""
        cr=self._principal.get_controlador_reporte()
        match opcion:
            case 28:
                id=self._elegir_persona()
                desde,hasta=self._leer_fecha("Desde"),self._leer_fecha("Hasta")
                tipo=self._pedir_campo(f"Tipo de comida ({self._lista_enum(TipoComida)}, vacío = todas)",
                                       lambda v:Consumo().validar_tipo_comida(v) if v.strip() else None)
                return cr.reporte_historial(id,desde,hasta,tipo)
            case 29:
                id=self._elegir_persona()
                nutriente=self._pedir_campo(f"Nutriente ({self._lista_enum(TipoNutriente)})",ReglaDeAlerta().validar_nutriente)
                return cr.reporte_sobre_umbral(id,nutriente,self._leer_numero("Umbral"))
            case 30:
                id=self._elegir_persona()
                return cr.reporte_por_categoria(id,self._leer_fecha("Desde"),self._leer_fecha("Hasta"))
            case 31:
                id=self._elegir_persona()
                return cr.reporte_promedio(id,self._leer_fecha("Desde"),self._leer_fecha("Hasta"))
            case 32:return cr.reporte_cumplimiento(self._leer_fecha("Desde"),self._leer_fecha("Hasta"))

    def mostrar_reporte(self,reporte:Reporte)->None:
        self.mostrar_mensaje(reporte)
        if self._confirmar("¿Exportar a CSV?"):
            nombre=self._leer_texto("Nombre del archivo (sin extensión)")
            ruta=os.path.join(self.CARPETA_REPORTES,nombre+".csv")
            reporte.exportar_csv(ruta)
            self.mostrar_mensaje(f"Reporte exportado a {ruta}")
