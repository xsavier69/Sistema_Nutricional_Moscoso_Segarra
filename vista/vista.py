from datetime import date
from PyQt6 import QtCore,QtWidgets
from excepciones.nutricion_error import NutricionError
from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.enumeraciones import Rol

class Vista(QtWidgets.QWidget):
    """Base de las pantallas. Se muestran dentro de una ventana (la que tiene el menú)."""
    def __init__(self,ventana):
        super().__init__()
        self._ventana=ventana
        self._principal=ventana.principal
        self.setupUi(self)

        for caja in self.findChildren(QtWidgets.QDoubleSpinBox):caja.installEventFilter(self)
        for fecha in self.findChildren(QtWidgets.QDateEdit):fecha.setDate(date.today())
        for boton in self.findChildren(QtWidgets.QPushButton):
            if boton.objectName() in ("btnVolver","btnAceptar"):boton.clicked.connect(ventana.volver)

    def eventFilter(self,caja,evento):
        #en las cajas numéricas el punto y la coma valen como separador decimal
        if evento.type()==QtCore.QEvent.Type.KeyPress and evento.text() in (".",","):
            caja.lineEdit().insert(caja.locale().decimalPoint())
            return True
        return super().eventFilter(caja,evento)

    def mostrar(self):raise NotImplementedError

    def mostrar_mensaje(self,mensaje):QtWidgets.QMessageBox.information(self,"Sistema Nutricional",mensaje)
    def mostrar_error(self,error):QtWidgets.QMessageBox.warning(self,"Error",error.obtener_mensaje())
    def _confirmar(self,pregunta):
        return QtWidgets.QMessageBox.question(self,"Confirmar",pregunta)==QtWidgets.QMessageBox.StandardButton.Yes

    def _conectar(self,boton,accion):boton.clicked.connect(lambda:self._ejecutar(accion))
    def _ejecutar(self,accion):
        try:accion()
        except NutricionError as e:self.mostrar_error(e)

    def _validar_campo(self,control,validar,valor):
        """Si el dato es inválido, el cursor va solo a ese campo; los demás quedan como estaban."""
        try:return validar(valor)
        except NutricionError:
            control.setFocus()
            raise

    def _exigir_seleccion(self,elegido):
        if not elegido:raise DatoInvalidoError("selección","primero elija un registro")

    def _llenar_combo(self,combo,pares):
        combo.clear()
        combo.addItem("Seleccione...",None)
        for texto,dato in pares:combo.addItem(texto,dato)

    def _dato_elegido(self,combo,campo):
        if combo.currentData() is None:
            combo.setFocus()
            raise DatoInvalidoError(campo,combo.currentText())
        return combo.currentData()

    #el usuario solo trabaja sobre sí mismo; el administrador elige la persona
    def _llenar_personas(self,combo):
        activa=self._principal.get_persona_activa()
        personas=[activa]
        if activa.get_rol()==Rol.ADMINISTRADOR:personas=self._principal.get_controlador_persona().listar_personas()
        self._llenar_combo(combo,map(lambda p:(p.get_nombre(),p.get_id()),personas))
        combo.setCurrentIndex(combo.findData(activa.get_id()))

    def _llenar_tabla(self,tabla,filas):
        tabla.setRowCount(0)
        for fila in filas:
            numero=tabla.rowCount()
            tabla.insertRow(numero)
            for columna,valor in enumerate(fila[:tabla.columnCount()]):
                tabla.setItem(numero,columna,QtWidgets.QTableWidgetItem(str(valor)))
        if tabla.rowCount():tabla.resizeColumnsToContents()   #vacía conserva el ancho del diseño

    def _celda_elegida(self,tabla):
        """Texto de la primera columna de la fila seleccionada, o None."""
        if not tabla.selectedItems():return None
        return tabla.item(tabla.currentRow(),0).text()
