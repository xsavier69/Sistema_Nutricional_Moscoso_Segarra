from datetime import date
from PyQt6 import QtCore,QtWidgets
from excepciones.nutricion_error import NutricionError
from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.conversiones import texto_fecha
from modelo.enumeraciones import Rol

class Vista(QtWidgets.QWidget):
    """Base de las pantallas. Se muestran dentro de una ventana (la que tiene el menú)."""
    ANCHO_MAXIMO_COLUMNA=320   #más ancho, el texto se parte en varias líneas

    def __init__(self,ventana):
        super().__init__()
        self._ventana=ventana
        self._principal=ventana.principal
        self.setupUi(self)

        for caja in self.findChildren(QtWidgets.QDoubleSpinBox):caja.installEventFilter(self)
        for fecha in self.findChildren(QtWidgets.QDateEdit):fecha.setDate(date.today())
        for boton in self.findChildren(QtWidgets.QPushButton):
            if boton.objectName() in ("btnVolver","btnAceptar"):boton.clicked.connect(lambda:ventana.volver())
        #los encabezados se leen completos aunque la tabla esté vacía (la última columna se estira sola)
        for tabla in self.findChildren(QtWidgets.QTableWidget):
            for columna in range(tabla.columnCount()-1):
                tabla.setColumnWidth(columna,max(tabla.columnWidth(columna),tabla.horizontalHeader().sectionSizeHint(columna)))

    def eventFilter(self,caja,evento):
        #en las cajas numéricas el punto y la coma valen como separador decimal
        if evento.type()==QtCore.QEvent.Type.KeyPress and evento.text() in (".",","):
            caja.lineEdit().insert(caja.locale().decimalPoint())
            return True
        return super().eventFilter(caja,evento)

    def mostrar(self):raise NotImplementedError

    def mostrar_mensaje(self,mensaje):QtWidgets.QMessageBox.information(self,"::NUTRIPLAN:: Aviso",mensaje)
    def mostrar_error(self,error):QtWidgets.QMessageBox.warning(self,"::NUTRIPLAN:: Error",error.obtener_mensaje())
    def _confirmar(self,pregunta):
        return QtWidgets.QMessageBox.question(self,"::NUTRIPLAN:: Confirmar",pregunta)==QtWidgets.QMessageBox.StandardButton.Yes

    def _conectar(self,boton,accion):boton.clicked.connect(lambda:self._ejecutar(accion))
    def _ejecutar(self,accion):
        try:accion()
        except NutricionError as e:self.mostrar_error(e)

    def _enfocar(self,control):
        """Pone el cursor en el campo; si está en otra pestaña, la muestra primero."""
        for grupo in self.findChildren(QtWidgets.QTabWidget):
            for pagina in range(grupo.count()):
                if grupo.widget(pagina).isAncestorOf(control):grupo.setCurrentIndex(pagina)
        control.setFocus()

    def _validar_campo(self,control,validar,valor):
        """Si el dato es inválido, el cursor va solo a ese campo; los demás quedan como estaban."""
        try:return validar(valor)
        except NutricionError:
            self._enfocar(control)
            raise

    def _exigir_seleccion(self,elegido):
        if not elegido:raise NutricionError("Primero elija un registro de la tabla.")

    def _llenar_combo(self,combo,pares):
        combo.clear()
        combo.addItem("Seleccione...",None)
        for texto,dato in pares:combo.addItem(texto,dato)

    def _dato_elegido(self,combo,campo):
        if combo.currentData() is None:
            self._enfocar(combo)
            raise DatoInvalidoError(campo,combo.currentText())
        return combo.currentData()

    def _llenar_personas(self,combo):
        activa=self._principal.get_persona_activa()
        personas=[activa]
        if activa.get_rol()==Rol.ADMINISTRADOR:personas=self._principal.get_controlador_persona().listar_personas()
        else:
            #el usuario solo trabaja sobre sí mismo: el campo Persona no se muestra
            distribucion=combo.parentWidget().layout()
            if isinstance(distribucion,QtWidgets.QFormLayout):distribucion.setRowVisible(combo,False)
            else:
                combo.hide()
                self.lblPersona.hide()
        self._llenar_combo(combo,map(lambda p:(p.get_nombre(),p.get_id()),personas))
        combo.setCurrentIndex(combo.findData(activa.get_id()))

    def _llenar_tabla(self,tabla,filas):
        tabla.setRowCount(0)
        for fila in filas:
            numero=tabla.rowCount()
            tabla.insertRow(numero)
            for columna,valor in enumerate(fila[:tabla.columnCount()]):
                if isinstance(valor,date):valor=texto_fecha(valor)
                tabla.setItem(numero,columna,QtWidgets.QTableWidgetItem(str(valor)))
        if not tabla.rowCount():return   #vacía conserva el ancho del diseño
        #la última columna no se toca: se estira hasta el borde y su texto largo se parte en líneas
        for columna in range(tabla.columnCount()-1):
            tabla.resizeColumnToContents(columna)
            if tabla.columnWidth(columna)>self.ANCHO_MAXIMO_COLUMNA:tabla.setColumnWidth(columna,self.ANCHO_MAXIMO_COLUMNA)
        tabla.resizeRowsToContents()

    def _celda_elegida(self,tabla):
        """Texto de la primera columna de la fila seleccionada, o None."""
        if not tabla.selectedItems():return None
        return tabla.item(tabla.currentRow(),0).text()

    def closeEvent(self,evento):
        self._ventana.volver()
        evento.accept()