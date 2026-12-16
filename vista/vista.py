from datetime import date
from PyQt6 import QtCore,QtWidgets
from excepciones.nutricion_error import NutricionError
from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.conversiones import texto_fecha
from modelo.enumeraciones import Rol

class BotonesConEnter:
    #Qt solo pulsa con espacio, con esto también con Enter
    def eventFilter(self,control,evento):
        teclas=(QtCore.Qt.Key.Key_Return,QtCore.Qt.Key.Key_Enter)
        if evento.type()==QtCore.QEvent.Type.KeyPress and isinstance(control,QtWidgets.QPushButton) and evento.key() in teclas:
            control.click()
            return True
        return super().eventFilter(control,evento)


class Vista(BotonesConEnter,QtWidgets.QWidget):
    """base de las pantallas"""
    TITULO="::NUTRIPLAN::"   #va al inicio de los avisos

    def __init__(self,ventana):
        super().__init__()
        self.ventana=ventana
        self.principal=ventana.principal
        self.setupUi(self)

        for caja in self.findChildren(QtWidgets.QDoubleSpinBox):caja.installEventFilter(self)
        for fecha in self.findChildren(QtWidgets.QDateEdit):fecha.setDate(date.today())
        for boton in self.findChildren(QtWidgets.QPushButton):
            boton.installEventFilter(self)
            if boton.objectName() in ("btnVolver","btnAceptar"):boton.clicked.connect(lambda:ventana.volver())
        #para que se lean los encabezados
        for tabla in self.findChildren(QtWidgets.QTableWidget):
            tabla.setTabKeyNavigation(False)   #que Tab salga de la tabla
            tabla.installEventFilter(self)     #para reajustar al cambiar de tamaño
            for columna in range(tabla.columnCount()-1):
                tabla.setColumnWidth(columna,max(tabla.columnWidth(columna),tabla.horizontalHeader().sectionSizeHint(columna)))

    def eventFilter(self,caja,evento):
        if isinstance(caja,QtWidgets.QTableWidget):
            if evento.type()==QtCore.QEvent.Type.Resize and caja.rowCount():self._ajustar_tabla(caja)
        #punto o coma para los decimales
        elif evento.type()==QtCore.QEvent.Type.KeyPress and evento.text() in (".",","):
            caja.lineEdit().insert(caja.locale().decimalPoint())
            return True
        return super().eventFilter(caja,evento)

    def mostrar(self):raise NotImplementedError

    def mostrar_mensaje(self,mensaje):QtWidgets.QMessageBox.information(self,self.TITULO+" Aviso",mensaje)
    def mostrar_error(self,error):QtWidgets.QMessageBox.warning(self,self.TITULO+" Error",error.obtener_mensaje())
    def _confirmar(self,pregunta):
        return QtWidgets.QMessageBox.question(self,self.TITULO+" Confirmar",pregunta)==QtWidgets.QMessageBox.StandardButton.Yes

    def _conectar(self,boton,accion):boton.clicked.connect(lambda:self._ejecutar(accion))
    def _ejecutar(self,accion):
        try:accion()
        except NutricionError as e:self.mostrar_error(e)

    def _enfocar(self,control):
        """cursor al campo, cambiando de pestaña si hace falta"""
        for grupo in self.findChildren(QtWidgets.QTabWidget):
            for pagina in range(grupo.count()):
                if grupo.widget(pagina).isAncestorOf(control):grupo.setCurrentIndex(pagina)
        control.setFocus()

    def _validar_campo(self,control,validar,valor):
        """si está mal el cursor va solo a ese campo"""
        try:return validar(valor)
        except NutricionError:
            self._enfocar(control)
            raise

    def _exigir_seleccion(self,elegido):
        if not elegido:raise NutricionError("Primero elija un registro de la tabla.")

    def _dato_elegido(self,combo,campo):
        if combo.currentData() is None:
            self._enfocar(combo)
            raise DatoInvalidoError(campo,combo.currentText())
        return combo.currentData()

    def _llenar_nombres(self,combo,objetos):
        combo.clear()
        combo.addItem("Seleccione...",None)
        for o in objetos:combo.addItem(o.nombre,o.id)

    def _poner_unidad(self,combo,caja):
        #bebidas en ml, 1 ml cuenta como 1 g
        id=combo.currentData()
        unidad=self.principal.controlador_alimento.buscar_alimento(id).unidad() if id else "g"
        caja.setSuffix(" "+unidad)

    #avisa y vuelve a cargar la pantalla
    def refrescar(self):raise NotImplementedError
    def _terminar(self,mensaje):
        self.mostrar_mensaje(mensaje)
        self.refrescar()

    def _eliminar(self,elegido,pregunta,accion,mensaje):
        self._exigir_seleccion(elegido)
        if self._confirmar(pregunta):
            accion(elegido)
            self._terminar(mensaje)

    def _llenar_personas(self,combo):
        activa=self.principal.get_persona_activa()
        personas=[activa]
        if activa.rol==Rol.ADMINISTRADOR:personas=self.principal.controlador_persona.listar_personas()
        else:
            #el usuario solo se ve a sí mismo
            distribucion=combo.parentWidget().layout()
            if isinstance(distribucion,QtWidgets.QFormLayout):distribucion.setRowVisible(combo,False)
            else:
                combo.hide()
                self.lblPersona.hide()
        self._llenar_nombres(combo,personas)
        combo.setCurrentIndex(combo.findData(activa.id))

    def _llenar_tabla(self,tabla,filas):
        tabla.setRowCount(0)
        for fila in filas:
            numero=tabla.rowCount()
            tabla.insertRow(numero)
            for columna,valor in enumerate(fila[:tabla.columnCount()]):
                if isinstance(valor,date):valor=texto_fecha(valor)
                tabla.setItem(numero,columna,QtWidgets.QTableWidgetItem(str(valor)))
        if not tabla.rowCount():   #vacía queda como en el diseño
            tabla.horizontalHeader().setStretchLastSection(True)
            return
        self._ajustar_tabla(tabla)

    def _ajustar_tabla(self,tabla):
        #las columnas cortas quedan completas y las largas se parten en varias líneas
        tabla.setWordWrap(True)
        tabla.horizontalHeader().setStretchLastSection(False)
        tabla.resizeColumnsToContents()
        libre=tabla.width()-2*tabla.frameWidth()-tabla.verticalScrollBar().sizeHint().width()
        orden=sorted(range(tabla.columnCount()),key=tabla.columnWidth)
        for puesto,columna in enumerate(orden):
            ancho=min(tabla.columnWidth(columna),libre//(len(orden)-puesto))
            tabla.setColumnWidth(columna,ancho)
            libre-=ancho
        tabla.horizontalHeader().setStretchLastSection(True)
        tabla.resizeRowsToContents()

    def _celda_elegida(self,tabla):
        """primera columna de la fila elegida o None"""
        if not tabla.selectedItems():return None
        return tabla.item(tabla.currentRow(),0).text()

    def closeEvent(self,evento):
        self.ventana.volver()
        evento.accept()