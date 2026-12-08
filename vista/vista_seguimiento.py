import os
from datetime import date,timedelta
from PyQt6 import QtWidgets
import matplotlib.pyplot as plt
from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.conversiones import a_texto
from modelo.consumo import Consumo
from modelo.objetivo_nutricional import ObjetivoNutricional
from modelo.objetivo_peso import ObjetivoPeso
from modelo.regla_de_alerta import ReglaDeAlerta
from vista.vista import Vista
from vista.ventanas.frmObjetivo import Ui_frmObjetivo
from vista.ventanas.frmAlerta import Ui_frmAlerta
from vista.ventanas.frmRegla import Ui_frmRegla
from vista.ventanas.frmReporte import Ui_frmReporte

class VistaObjetivo(Vista,Ui_frmObjetivo):
    def __init__(self,ventana):
        super().__init__(ventana)
        self._conectar(self.btnNuevo,self.limpiar)
        self._conectar(self.btnLimpiar,self.limpiar)
        self._conectar(self.btnGuardar,self.pedir_datos_objetivo)
        self._conectar(self.btnEliminar,self.eliminar)
        self._conectar(self.btnEvaluar,self.evaluar)
        self.cmbPersona.currentIndexChanged.connect(lambda:self._ejecutar(self.evaluar))

    def mostrar(self):
        self._llenar_personas(self.cmbPersona)
        self.dtDesde.setDate(date.today()-timedelta(30))
        self.limpiar()
        self.evaluar()

    def limpiar(self):
        self.tblObjetivos.clearSelection()
        self.dtFechaInicio.setDate(date.today())
        self.dtFechaFin.setDate(date.today())
        self.rbtNutricional.setChecked(True)
        self.cmbNutriente.setCurrentIndex(0)
        for caja in (self.dspnValorMinimo,self.dspnValorMaximo,self.dspnPesoMeta,self.dspnTolerancia):
            caja.setValue(caja.minimum())

    def pedir_datos_objetivo(self):
        id=self._dato_elegido(self.cmbPersona,"persona")
        o=ObjetivoNutricional()
        inicio=self.dtFechaInicio.date().toPyDate()
        fin=self._validar_campo(self.dtFechaFin,lambda v:o.validar_fecha_fin(v,inicio),self.dtFechaFin.date().toPyDate())
        if self.rbtNutricional.isChecked():
            nutriente=self._validar_campo(self.cmbNutriente,o.validar_nutriente,self.cmbNutriente.currentText())
            minimo=self.dspnValorMinimo.value()
            maximo=self._validar_campo(self.dspnValorMaximo,lambda v:o.validar_valor_maximo(v,minimo),self.dspnValorMaximo.value())
            objetivo=ObjetivoNutricional(0,inicio,fin,nutriente,minimo,maximo)
        else:
            objetivo=ObjetivoPeso(0,inicio,fin,self.dspnPesoMeta.value(),self.dspnTolerancia.value())
        self._principal.get_controlador_seguimiento().agregar_objetivo(id,objetivo)
        self.mostrar_mensaje("Objetivo agregado.")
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
        return [objetivo.get_id(),descripcion,f"{objetivo.get_fecha_inicio()} a {objetivo.get_fecha_fin()}",
                "Sí" if cumple else "No",f"{porcentaje:.0f}"]

    def mostrar_evaluacion(self,resultados):self._llenar_tabla(self.tblObjetivos,map(self._fila,resultados.items()))


class VistaAlerta(Vista,Ui_frmAlerta):
    def __init__(self,ventana):
        super().__init__(ventana)
        self._conectar(self.btnDetectar,self.detectar)

    def mostrar(self):self._llenar_personas(self.cmbPersona)

    def detectar(self):
        id=self._dato_elegido(self.cmbPersona,"persona")
        alertas=self._principal.get_controlador_seguimiento().detectar_alertas(id,self.dtFecha.date().toPyDate())
        self.mostrar_alertas(alertas)
        if not alertas:self.mostrar_mensaje("No hay alertas en esa fecha.")

    def mostrar_alertas(self,alertas):
        self._llenar_tabla(self.tblAlertas,map(lambda a:[a.get_fecha(),a.get_gravedad(),a.get_origen(),a.get_mensaje()],alertas))


class VistaRegla(Vista,Ui_frmRegla):
    def __init__(self,ventana):
        super().__init__(ventana)
        self._conectar(self.btnNuevo,self.limpiar)
        self._conectar(self.btnLimpiar,self.limpiar)
        self._conectar(self.btnGuardar,self.pedir_datos_regla)
        self._conectar(self.btnEliminar,self.eliminar)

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

    def __init__(self,ventana):
        super().__init__(ventana)
        self._reporte=None
        self._conectar(self.btnGenerar,self.pedir_parametros)
        self._conectar(self.btnGraficar,self.graficar)
        self._conectar(self.btnExportar,self.exportar)
        self._conectar(self.btnLimpiar,self.limpiar)

    def mostrar(self):
        #el reporte de todas las personas no existe en la lista del usuario
        if self.OPCION_CUMPLIMIENTO not in self._principal.get_persona_activa().get_rol().opciones_permitidas():
            self.cmbTipoReporte.removeItem(self.cmbTipoReporte.findText("Cumplimiento de objetivos"))
        self._llenar_personas(self.cmbPersona)
        self.limpiar()

    def limpiar(self):
        self._reporte=None
        self.cmbTipoReporte.setCurrentIndex(0)
        self.cmbTipoComida.setCurrentIndex(0)
        self.cmbNutriente.setCurrentIndex(0)
        self.dtDesde.setDate(date.today()-timedelta(30))
        self.dtHasta.setDate(date.today())
        self.dspnUmbral.setValue(0)
        self.lblTituloReporte.setText("Reporte sin generar")
        self.tblReporte.setRowCount(0)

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
            case otro:
                self.cmbTipoReporte.setFocus()
                raise DatoInvalidoError("reporte",otro)
        self.mostrar_reporte(reporte)

    def mostrar_reporte(self,reporte):
        self._reporte=reporte
        self.lblTituloReporte.setText(reporte.get_titulo())
        self.tblReporte.setColumnCount(len(reporte.get_encabezados()))
        self.tblReporte.setHorizontalHeaderLabels(reporte.get_encabezados())
        self._llenar_tabla(self.tblReporte,reporte.get_filas())

    def graficar(self):
        """Barras con la primera columna del reporte como nombre y la última como valor."""
        if not self._reporte or not self._reporte.get_filas():
            raise DatoInvalidoError("reporte","primero genere un reporte con datos")
        medida=self._reporte.get_encabezados()[-1]
        totales={}
        for fila in self._reporte.get_filas():
            nombre=fila[0]
            if medida=="Cumplimiento %":nombre+=" "+fila[1].split()[0]   #una barra por cada objetivo
            totales[nombre]=totales.get(nombre,0)+float(fila[-1])   #el historial suma las calorías de cada día

        plt.figure()
        plt.bar(list(totales),list(totales.values()))
        plt.title(self._reporte.get_titulo(),fontsize=10)
        plt.ylabel(medida)
        plt.xticks(rotation=45,ha="right")
        plt.tight_layout()
        plt.show(block=False)   #sin bloquear: el programa sigue usándose con el gráfico abierto

    def exportar(self):
        if not self._reporte:raise DatoInvalidoError("reporte","primero genere un reporte")
        nombre,aceptado=QtWidgets.QInputDialog.getText(self,"Exportar","Nombre del archivo (sin extensión):")
        if not aceptado:return
        ruta=os.path.join(self.CARPETA_REPORTES,a_texto(nombre,"nombre del archivo")+".dat")
        self._reporte.exportar_dat(ruta)
        self.mostrar_mensaje(f"Reporte exportado a {ruta}")
