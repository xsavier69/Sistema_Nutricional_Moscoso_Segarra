import os
from datetime import date,timedelta
from PyQt6 import QtCore,QtWidgets
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from excepciones.nutricion_error import NutricionError
from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.conversiones import texto_fecha
from modelo.consumo import Consumo
from modelo.persona import Persona
from modelo.objetivo_nutricional import ObjetivoNutricional
from modelo.objetivo_peso import ObjetivoPeso
from modelo.regla_de_alerta import ReglaDeAlerta
from vista.vista import Vista
from vista.ventanas.frmObjetivo import Ui_frmObjetivo
from vista.ventanas.frmAlerta import Ui_frmAlerta
from vista.ventanas.frmRegla import Ui_frmRegla
from vista.ventanas.frmReporte import Ui_frmReporte
from vista.ventanas.frmGrafico import Ui_frmGrafico

class VistaObjetivo(Vista,Ui_frmObjetivo):
    DIAS_DE_VIGENCIA=30

    def __init__(self,ventana):
        super().__init__(ventana)
        self._conectar(self.btnLimpiar,self.limpiar)
        self._conectar(self.btnGuardar,self.pedir_datos_objetivo)
        self._conectar(self.btnEliminar,self.eliminar)
        self._conectar(self.btnEvaluar,self.evaluar)
        self.cmbPersona.currentIndexChanged.connect(lambda:self._ejecutar(self._cambiar_persona))
        #al cambiar el tipo, el diseño muestra solo su grupo; aquí se deja así desde el inicio
        self.grpObjetivoNutricional.setVisible(self.rbtNutricional.isChecked())
        self.grpObjetivoPeso.setVisible(self.rbtPeso.isChecked())

    def mostrar(self):
        self._llenar_personas(self.cmbPersona)
        self.dtDesde.setDate(date.today()-timedelta(30))
        self.limpiar()
        self.evaluar()

    def limpiar(self):
        self.tblObjetivos.clearSelection()
        self.dtFechaInicio.setDate(date.today())
        self.dtFechaFin.setDate(date.today()+timedelta(self.DIAS_DE_VIGENCIA))
        self.rbtNutricional.setChecked(True)
        self.cmbNutriente.setCurrentIndex(0)
        self.cmbTipoObjetivoPeso.setCurrentIndex(0)
        for caja in (self.dspnValorMinimo,self.dspnValorMaximo,self.dspnPesoMeta,self.dspnTolerancia):
            caja.setValue(caja.minimum())
        self._poner_peso_actual()

    def _poner_peso_actual(self):
        #la meta de peso parte del peso actual de la persona
        if self.cmbPersona.currentData():
            self.dspnPesoMeta.setValue(self._principal.get_controlador_persona().buscar_persona(self.cmbPersona.currentData()).get_peso_actual_kg())

    def _cambiar_persona(self):
        self._poner_peso_actual()
        self.evaluar()

    def pedir_datos_objetivo(self):
        id=self._dato_elegido(self.cmbPersona,"persona")
        persona=self._principal.get_controlador_persona().buscar_persona(id)
        o=ObjetivoNutricional()
        inicio=self.dtFechaInicio.date().toPyDate()
        fin=self._validar_campo(self.dtFechaFin,lambda v:o.validar_fecha_fin(v,inicio),self.dtFechaFin.date().toPyDate())
        if self.rbtNutricional.isChecked():
            nutriente=self._validar_campo(self.cmbNutriente,o.validar_nutriente,self.cmbNutriente.currentText())
            minimo=self.dspnValorMinimo.value()
            maximo=self._validar_campo(self.dspnValorMaximo,lambda v:o.validar_maximo_para(persona,v,minimo,nutriente),self.dspnValorMaximo.value())
            objetivo=ObjetivoNutricional(0,inicio,fin,nutriente,minimo,maximo)
        else:
            p=ObjetivoPeso()
            tipo=self._validar_campo(self.cmbTipoObjetivoPeso,p.validar_tipo,self.cmbTipoObjetivoPeso.currentText())
            meta=self._validar_campo(self.dspnPesoMeta,lambda v:p.validar_meta_para(persona,v,tipo,inicio,fin),self.dspnPesoMeta.value())
            tolerancia=self._validar_campo(self.dspnTolerancia,p.validar_tolerancia_kg,self.dspnTolerancia.value())
            objetivo=ObjetivoPeso(0,inicio,fin,meta,tolerancia,tipo)
        self._principal.get_controlador_seguimiento().agregar_objetivo(id,objetivo)
        self.mostrar_mensaje("Objetivo agregado. Se crearon sus reglas de alerta según los datos de la persona.")
        self.evaluar()

    def eliminar(self):
        elegido=self._celda_elegida(self.tblObjetivos)
        self._exigir_seleccion(elegido)
        if not self._confirmar("¿Eliminar el objetivo seleccionado?"):return
        self._principal.get_controlador_seguimiento().eliminar_objetivo(self.cmbPersona.currentData(),int(elegido))
        self.mostrar_mensaje("Objetivo eliminado.")
        self.evaluar()

    def evaluar(self):
        id=self.cmbPersona.currentData()
        if not id:return self.mostrar_evaluacion({})
        self.mostrar_evaluacion(self._principal.get_controlador_seguimiento().evaluar_objetivos(
            id,self.dtDesde.date().toPyDate(),self.dtHasta.date().toPyDate()))

    def _fila(self,par):
        objetivo,cumple=par
        persona=self._principal.get_controlador_persona().buscar_persona(self.cmbPersona.currentData())
        porcentaje=objetivo.calcular_cumplimiento(persona,self.dtDesde.date().toPyDate(),self.dtHasta.date().toPyDate(),
                                                  self._principal.get_controlador_alimento().buscar_alimento)
        descripcion=str(objetivo).split(" ",5)[5]   #sin el id ni las fechas, que tienen su columna
        return [objetivo.get_id(),descripcion,f"{texto_fecha(objetivo.get_fecha_inicio())} a {texto_fecha(objetivo.get_fecha_fin())}",
                "Sí" if cumple else "No",f"{porcentaje:.0f}"]

    def mostrar_evaluacion(self,resultados):self._llenar_tabla(self.tblObjetivos,map(self._fila,resultados.items()))


class VistaAlerta(Vista,Ui_frmAlerta):
    def __init__(self,ventana):
        super().__init__(ventana)
        self._conectar(self.btnDetectar,self.detectar)

    def mostrar(self):self._llenar_personas(self.cmbPersona)

    def detectar(self):
        id=self._dato_elegido(self.cmbPersona,"persona")
        cs=self._principal.get_controlador_seguimiento()
        if not cs.listar_reglas():raise NutricionError("No hay reglas de alerta registradas; el administrador debe registrarlas.")
        alertas=cs.detectar_alertas(id,self.dtFecha.date().toPyDate())
        self.mostrar_alertas(alertas)
        if not alertas:self.mostrar_mensaje("No hay alertas en esa fecha.")

    def mostrar_alertas(self,alertas):
        self._llenar_tabla(self.tblAlertas,map(lambda a:[a.get_fecha(),a.get_gravedad(),a.get_origen(),a.get_mensaje()],alertas))


class VistaRegla(Vista,Ui_frmRegla):
    def __init__(self,ventana):
        super().__init__(ventana)
        self._conectar(self.btnLimpiar,self.limpiar)
        self._conectar(self.btnGuardar,self.pedir_datos_regla)
        self._conectar(self.btnEliminar,self.eliminar)
        self.tblReglas.itemSelectionChanged.connect(self.cargar_seleccion)
        self.cmbTipoRegla.currentIndexChanged.connect(self._activar_nutriente)

    def mostrar(self):
        reglas=self._principal.get_controlador_seguimiento().listar_reglas()
        self._llenar_tabla(self.tblReglas,map(lambda r:[r.get_nombre(),r.get_tipo().name,
                           r.get_nutriente().name if r.get_nutriente() else "-",f"{r.get_limite():g}",r.get_gravedad()],reglas))
        self.limpiar()

    def limpiar(self):
        self.tblReglas.clearSelection()
        self.txtNombre.clear()
        self.cmbTipoRegla.setCurrentIndex(0)
        self.cmbNutriente.setCurrentIndex(0)
        self.dspnLimite.setValue(0)
        self.spnGravedad.setValue(self.spnGravedad.minimum())

    def _activar_nutriente(self):
        #el nutriente solo se usa en las reglas de límite máximo o mínimo
        usa=self.cmbTipoRegla.currentIndex()>0 and ReglaDeAlerta().usa_nutriente(
            ReglaDeAlerta().validar_tipo(self.cmbTipoRegla.currentText()))
        self.cmbNutriente.setEnabled(usa)
        self.lblNutriente.setEnabled(usa)
        if not usa:self.cmbNutriente.setCurrentIndex(0)

    def cargar_seleccion(self):
        elegido=self._celda_elegida(self.tblReglas)
        if elegido is None:return
        for regla in self._principal.get_controlador_seguimiento().listar_reglas():
            if regla.get_nombre()==elegido:
                self.txtNombre.setText(regla.get_nombre())
                self.cmbTipoRegla.setCurrentText(regla.get_tipo().name)
                if regla.get_nutriente():self.cmbNutriente.setCurrentText(regla.get_nutriente().name)
                self.dspnLimite.setValue(regla.get_limite())
                self.spnGravedad.setValue(regla.get_gravedad())

    def pedir_datos_regla(self):
        r=ReglaDeAlerta()
        nombre=self._validar_campo(self.txtNombre,r.validar_nombre,self.txtNombre.text())
        tipo=self._validar_campo(self.cmbTipoRegla,r.validar_tipo,self.cmbTipoRegla.currentText())
        nutriente=None
        if r.usa_nutriente(tipo):
            nutriente=self._validar_campo(self.cmbNutriente,r.validar_nutriente,self.cmbNutriente.currentText())
        self._principal.get_controlador_seguimiento().agregar_regla(
            ReglaDeAlerta(nombre,tipo,nutriente,self.dspnLimite.value(),self.spnGravedad.value()))
        self.mostrar_mensaje("Regla agregada.")
        self.mostrar()

    def eliminar(self):
        elegido=self._celda_elegida(self.tblReglas)
        self._exigir_seleccion(elegido)
        if not self._confirmar("¿Eliminar la regla seleccionada?"):return
        self._principal.get_controlador_seguimiento().eliminar_regla(elegido)
        self.mostrar_mensaje("Regla eliminada.")
        self.mostrar()


class VistaReporte(Vista,Ui_frmReporte):
    CARPETA_REPORTES="reportes"
    OPCION_CUMPLIMIENTO=32   #número del reporte de todas las personas en Rol.opciones_permitidas()
    #campos que usa cada reporte; los demás se desactivan
    CAMPOS={"Historial de consumos":("cmbPersona","dtDesde","dtHasta","cmbTipoComida"),
            "Días sobre un umbral":("cmbPersona","cmbNutriente","dspnUmbral"),
            "Consumo por categoría":("cmbPersona","dtDesde","dtHasta"),
            "Promedio diario":("cmbPersona","dtDesde","dtHasta"),
            "Cumplimiento de objetivos":("dtDesde","dtHasta"),
            "Evolución de peso e IMC":("cmbPersona","dtDesde","dtHasta"),
            "Balance de macronutrientes":("cmbPersona","dtDesde","dtHasta")}
    PARAMETROS=("cmbPersona","dtDesde","dtHasta","cmbTipoComida","cmbNutriente","dspnUmbral")
    #el promedio mezcla kcal, g y mg, y el cumplimiento solo vale 0 o 100: en barras no dicen nada
    GRAFICABLES=("Historial de consumos","Días sobre un umbral","Consumo por categoría","Evolución de peso e IMC","Balance de macronutrientes")

    def __init__(self,ventana):
        super().__init__(ventana)
        self._reporte=None
        self._tipo=""   #tipo del reporte generado, para elegir su gráfico
        self._conectar(self.btnGenerar,self.pedir_parametros)
        self._conectar(self.btnGraficar,self.graficar)
        self._conectar(self.btnExportar,self.exportar)
        self._conectar(self.btnLimpiar,self.limpiar)
        self.cmbTipoReporte.currentIndexChanged.connect(self._activar_campos)

    def mostrar(self):
        #el reporte de todas las personas no existe en la lista del usuario
        if self.OPCION_CUMPLIMIENTO not in self._principal.get_persona_activa().get_rol().opciones_permitidas():
            self.cmbTipoReporte.removeItem(self.cmbTipoReporte.findText("Cumplimiento de objetivos"))
        self._llenar_personas(self.cmbPersona)
        self.limpiar()

    def _activar_campos(self):
        usados=self.CAMPOS.get(self.cmbTipoReporte.currentText(),())
        self.btnGraficar.setVisible(self.cmbTipoReporte.currentText() in self.GRAFICABLES)
        for nombre in self.PARAMETROS:
            control=getattr(self,nombre)
            control.setEnabled(nombre in usados)
            self.formLayoutParametros.labelForField(control).setEnabled(nombre in usados)

    def limpiar(self):
        self._reporte=None
        self.cmbTipoReporte.setCurrentIndex(0)
        self.cmbTipoComida.setCurrentIndex(0)
        self.cmbNutriente.setCurrentIndex(0)
        self.dtDesde.setDate(date.today()-timedelta(30))
        self.dtHasta.setDate(date.today())
        self.dspnUmbral.setValue(0)
        self.lblTituloReporte.setText("Reporte sin generar")
        self.lblRecomendacion.setText("Recomendación: genere un reporte.")
        self.tblReporte.setRowCount(0)
        self._activar_campos()

    def pedir_parametros(self):
        cr=self._principal.get_controlador_reporte()
        desde,hasta=self.dtDesde.date().toPyDate(),self.dtHasta.date().toPyDate()
        match self.cmbTipoReporte.currentText():
            case "Historial de consumos":
                tipo=None
                if self.cmbTipoComida.currentText() not in ("Seleccione...","Todas"):
                    tipo=Consumo().validar_tipo_comida(self.cmbTipoComida.currentText())
                reporte=cr.reporte_historial(self._dato_elegido(self.cmbPersona,"persona"),desde,hasta,tipo)
            case "Días sobre un umbral":
                id=self._dato_elegido(self.cmbPersona,"persona")
                nutriente=self._validar_campo(self.cmbNutriente,ReglaDeAlerta().validar_nutriente,self.cmbNutriente.currentText())
                reporte=cr.reporte_sobre_umbral(id,nutriente,self.dspnUmbral.value())
            case "Consumo por categoría":
                reporte=cr.reporte_por_categoria(self._dato_elegido(self.cmbPersona,"persona"),desde,hasta)
            case "Promedio diario":
                reporte=cr.reporte_promedio(self._dato_elegido(self.cmbPersona,"persona"),desde,hasta)
            case "Cumplimiento de objetivos":
                reporte=cr.reporte_cumplimiento(desde,hasta)
            case "Evolución de peso e IMC":
                reporte=cr.reporte_imc(self._dato_elegido(self.cmbPersona,"persona"),desde,hasta)
            case "Balance de macronutrientes":
                reporte=cr.reporte_macronutrientes(self._dato_elegido(self.cmbPersona,"persona"),desde,hasta)
            case _:
                self.cmbTipoReporte.setFocus()
                raise NutricionError("Elija el tipo de reporte.")
        self._tipo=self.cmbTipoReporte.currentText()
        self.mostrar_reporte(reporte)

    def mostrar_reporte(self,reporte):
        self._reporte=reporte
        self.lblTituloReporte.setText(reporte.get_titulo())
        self.tblReporte.setColumnCount(len(reporte.get_encabezados()))
        self.tblReporte.setHorizontalHeaderLabels(reporte.get_encabezados())
        self._llenar_tabla(self.tblReporte,reporte.get_filas())
        self.lblRecomendacion.setText("Recomendación: "+reporte.get_recomendacion())

    def graficar(self):
        """Genera el reporte y abre su gráfico, con la recomendación, en una ventana propia."""
        self.pedir_parametros()
        if not self._reporte.get_filas():raise NutricionError("El reporte no tiene datos para graficar.")
        VistaGrafico(self,self._reporte,self._tipo).show()   #sin bloquear: el programa se sigue usando

    def exportar(self):
        if not self._reporte:raise NutricionError("Primero genere un reporte.")
        nombre,aceptado=QtWidgets.QInputDialog.getText(self,"::NUTRIPLAN:: Exportar","Nombre del archivo (sin extensión):")
        if not aceptado:return
        nombre=nombre.strip()
        #solo letras, números, espacios y guiones: así el archivo queda dentro de la carpeta de reportes
        if not nombre or not all(map(lambda c:c.isalnum() or c in " _-",nombre)):
            raise DatoInvalidoError("nombre del archivo",nombre)
        ruta=os.path.join(self.CARPETA_REPORTES,nombre+".dat")
        if os.path.exists(ruta) and not self._confirmar(f"Ya existe {ruta}. ¿Reemplazarlo?"):return
        self._reporte.exportar_dat(ruta)
        self.mostrar_mensaje(f"Reporte exportado a {os.path.abspath(ruta)}\nSe abre con el Bloc de notas.")


class VistaGrafico(QtWidgets.QDialog,Ui_frmGrafico):
    """Gráfico de matplotlib dentro de una ventana del programa."""
    COLORES_IMC=("#9ecae1","#a1d99b","#fdd49e","#fc9272")   #bajo peso, normal, sobrepeso, obesidad

    def __init__(self,padre,reporte,tipo):
        super().__init__(padre)
        self.setupUi(self)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose)
        figura=Figure()
        self.verticalLayoutGrafico.addWidget(FigureCanvasQTAgg(figura))
        self.lblRecomendacion.setText(reporte.get_recomendacion())
        ejes=figura.add_subplot()
        filas=reporte.get_filas()
        match tipo:
            case "Evolución de peso e IMC":self._imc(ejes,filas)
            case "Balance de macronutrientes":self._macronutrientes(ejes,filas)
            case _:self._barras(ejes,filas,reporte.get_encabezados()[-1])
        ejes.set_title(reporte.get_titulo(),fontsize=10)
        figura.tight_layout()

    def _barras(self,ejes,filas,medida):
        """La primera columna es el nombre de la barra y la última su valor (el historial suma cada día)."""
        totales={}
        for fila in filas:totales[fila[0]]=totales.get(fila[0],0)+float(fila[-1])
        ejes.bar(list(totales),list(totales.values()))
        ejes.set_ylabel(medida)
        ejes.tick_params(axis="x",labelrotation=45)

    def _imc(self,ejes,filas):
        """Curva del IMC sobre franjas de color con los rangos clínicos; cada punto lleva su peso."""
        imcs=list(map(lambda f:float(f[2]),filas))
        abajo,arriba=min(16,min(imcs)-1),max(32,max(imcs)+1)
        inferior=abajo
        for (limite,rango),color in zip(Persona.RANGOS_IMC,self.COLORES_IMC):
            ejes.axhspan(inferior,min(limite,arriba),color=color,alpha=0.5,label=rango.capitalize())
            inferior=limite
        fechas=list(map(lambda f:f[0],filas))
        ejes.plot(fechas,imcs,marker="o",color="black")
        for fecha,imc,fila in zip(fechas,imcs,filas):
            ejes.annotate(f"{fila[1]} kg",(fecha,imc),textcoords="offset points",xytext=(0,8),ha="center",fontsize=8)
        ejes.set_ylim(abajo,arriba)
        ejes.set_ylabel("IMC")
        ejes.tick_params(axis="x",labelrotation=45)
        ejes.legend(loc="upper left",fontsize=8)

    def _macronutrientes(self,ejes,filas):
        """Barras horizontales apiladas al 100 %: porcentaje calórico real frente a la meta."""
        izquierda=[0,0]
        for fila in filas:
            valores=[float(fila[2]),float(fila[4])]
            ejes.barh(["Real","Meta"],valores,left=izquierda,label=fila[0].capitalize())
            for posicion,(inicio,valor) in enumerate(zip(izquierda,valores)):
                if valor>=5:ejes.text(inicio+valor/2,posicion,f"{valor:.0f} %",ha="center",va="center")
            izquierda=[izquierda[0]+valores[0],izquierda[1]+valores[1]]
        ejes.set_xlim(0,100)
        ejes.set_xlabel("% de las calorías")
        ejes.legend(loc="upper center",bbox_to_anchor=(0.5,-0.15),ncol=3,fontsize=8)
