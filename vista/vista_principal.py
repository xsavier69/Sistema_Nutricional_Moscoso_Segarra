import sys
import traceback
from PyQt6 import QtCore,QtWidgets
import matplotlib.pyplot as plt
from excepciones.nutricion_error import NutricionError
from modelo.enumeraciones import Rol
from vista.vista import Vista
from vista.vista_persona import VistaPersona,VistaPerfil,VistaPeso
from vista.vista_alimentacion import VistaAlimento,VistaCatalogo,VistaReceta,VistaConsumo
from vista.vista_seguimiento import VistaObjetivo,VistaAlerta,VistaRegla,VistaReporte
from vista.ventanas.frmInicioSesion import Ui_frmInicioSesion
from vista.ventanas.frmAyuda import Ui_frmAyuda
from vista.ventanas.frmAcercaDe import Ui_frmAcercaDe
from vista.ventanas.MainWindowAdmin import Ui_MainWindowAdmin
from vista.ventanas.MainWindowUsuario import Ui_MainWindowUsuario

class VistaAyuda(Vista,Ui_frmAyuda):
    def mostrar(self):self.show()

class VistaAcercaDe(Vista,Ui_frmAcercaDe):
    def mostrar(self):self.show()


class VistaInicioSesion(QtWidgets.QMainWindow,Ui_frmInicioSesion):
    rol=None   #todavía no hay sesión

    def __init__(self,navegador):
        super().__init__()
        self.setupUi(self)
        self._navegador=navegador
        self.principal=navegador.principal

        self.btnIngresar.clicked.connect(self.iniciar_sesion)
        self.txtUsuario.returnPressed.connect(self.txtClave.setFocus)
        self.txtClave.returnPressed.connect(self.iniciar_sesion)
        self.btnCrearAdministrador.clicked.connect(lambda:self.abrir(VistaPersona))
        #sin cuentas no hay con qué iniciar sesión: solo se ofrece crear la del administrador
        hay_cuentas=bool(self.principal.get_controlador_persona().listar_personas())
        for control in (self.grpCredenciales,self.btnIngresar):control.setVisible(hay_cuentas)
        for control in (self.lblSinCuentas,self.btnCrearAdministrador):control.setVisible(not hay_cuentas)
        self.btnSalir.clicked.connect(self.close)
        self.actSalir.triggered.connect(self.close)
        self.actAyuda.triggered.connect(lambda:self.abrir(VistaAyuda))
        self.actAcercaDe.triggered.connect(lambda:self.abrir(VistaAcercaDe))

    def abrir(self,pantalla):
        nueva=pantalla(self)
        self.resize(nueva.width(),nueva.height()+self.menuBar().sizeHint().height())   #tamaño de la pantalla que entra
        self.setCentralWidget(nueva)
        nueva.mostrar()

    def volver(self):self._navegador.pedir_credenciales()
    def cerrar_sesion(self):self._navegador.pedir_credenciales()
    def cuenta_creada(self,usuario):self._navegador.pedir_credenciales(usuario)

    def iniciar_sesion(self):
        try:
            self.principal.iniciar_sesion(self.txtUsuario.text().strip(),self.txtClave.text())
            self._navegador.abrir_menu()
        except NutricionError as e:QtWidgets.QMessageBox.warning(self,"Error",e.obtener_mensaje())


class VistaMenu(QtWidgets.QMainWindow):
    """Ventana principal: el menú queda siempre visible y las pantallas se apilan sobre la portada."""
    def __init__(self,navegador):
        super().__init__()
        self.setupUi(self)
        self._navegador=navegador
        self.principal=navegador.principal
        self.rol=self.principal.get_persona_activa().get_rol()
        self._pila=QtWidgets.QStackedWidget()
        self._pila.addWidget(self.takeCentralWidget())
        self.setCentralWidget(self._pila)
        self.mostrar_sesion()

        self._conectar(self.actMiPerfil,VistaPerfil)
        self._conectar(self.actPeso,VistaPeso)
        self._conectar(self.actCatalogo,VistaCatalogo)
        self._conectar(self.actConsumos,VistaConsumo)
        self._conectar(self.actObjetivos,VistaObjetivo)
        self._conectar(self.actAlertas,VistaAlerta)
        self._conectar(self.actReportes,VistaReporte)
        self._conectar(self.actAyuda,VistaAyuda)
        self._conectar(self.actAcercaDe,VistaAcercaDe)
        self.actCerrarSesion.triggered.connect(self.cerrar_sesion)
        self.actSalir.triggered.connect(self.close)

    def _conectar(self,accion,pantalla):accion.triggered.connect(lambda:self.procesar_opcion(pantalla))

    def mostrar_sesion(self):
        persona=self.principal.get_persona_activa()
        self.lblSesionActiva.setText(f"Sesión: {persona.get_nombre()} ({persona.get_rol().name})")

    def procesar_opcion(self,pantalla):
        self.volver()
        nueva=pantalla(self)
        self._pila.addWidget(nueva)
        self._pila.setCurrentWidget(nueva)
        try:nueva.mostrar()
        except NutricionError as e:nueva.mostrar_error(e)

    def volver(self):
        if self._pila.count()>1:
            anterior=self._pila.widget(1)
            self._pila.removeWidget(anterior)
            anterior.deleteLater()

    def cerrar_sesion(self):
        self.principal.cerrar_sesion()
        self._navegador.pedir_credenciales()

    def closeEvent(self,evento):
        plt.close("all")   #un gráfico abierto no debe dejar el programa corriendo sin guardar
        super().closeEvent(evento)


class VistaUsuario(VistaMenu,Ui_MainWindowUsuario):pass


class VistaAdministrador(VistaMenu,Ui_MainWindowAdmin):
    def __init__(self,navegador):
        super().__init__(navegador)
        self._conectar(self.actPersonas,VistaPersona)
        self._conectar(self.actAlimentos,VistaAlimento)
        self._conectar(self.actRecetas,VistaReceta)
        self._conectar(self.actReglas,VistaRegla)
        self.actRestaurarRespaldo.triggered.connect(self.restaurar_respaldo)

    def restaurar_respaldo(self):
        respuesta=QtWidgets.QMessageBox.question(self,"Confirmar","Se perderán los cambios no guardados. ¿Restaurar?")
        if respuesta==QtWidgets.QMessageBox.StandardButton.Yes:self._navegador.restaurar_respaldo()


class VistaPrincipal:
    def __init__(self,principal):
        self.principal=principal
        self._ventana=None

    def mostrar(self):
        self._aplicacion=QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
        #siempre en claro: con Windows en modo oscuro el texto negro de las ventanas no se lee
        self._aplicacion.styleHints().setColorScheme(QtCore.Qt.ColorScheme.Light)
        #un fallo inesperado se informa sin cerrar el programa, para que los datos se guarden al salir
        sys.excepthook=self._informar_fallo
        self.pedir_credenciales()
        error=self.principal.get_error_carga()
        if error:
            pregunta=f"{error.obtener_mensaje()}\n¿Restaurar el respaldo?"
            if QtWidgets.QMessageBox.question(self._ventana,"Datos dañados",pregunta)==QtWidgets.QMessageBox.StandardButton.Yes:
                self.restaurar_respaldo()
        self._aplicacion.exec()

    def _informar_fallo(self,tipo,error,traza):
        traceback.print_exception(tipo,error,traza)
        QtWidgets.QMessageBox.critical(self._ventana,"Error inesperado",str(error))

    def _cambiar_ventana(self,nueva):
        anterior=self._ventana
        self._ventana=nueva
        nueva.show()
        if anterior:
            anterior.close()
            anterior.deleteLater()

    def pedir_credenciales(self,usuario=""):
        ventana=VistaInicioSesion(self)
        ventana.txtUsuario.setText(usuario)
        self._cambiar_ventana(ventana)
        if usuario:ventana.txtClave.setFocus()

    def abrir_menu(self):
        es_administrador=self.principal.get_persona_activa().get_rol()==Rol.ADMINISTRADOR
        self._cambiar_ventana(VistaAdministrador(self) if es_administrador else VistaUsuario(self))

    def restaurar_respaldo(self):
        try:
            self.principal.restaurar_respaldo()
            QtWidgets.QMessageBox.information(self._ventana,"Respaldo","Respaldo restaurado. Vuelva a iniciar sesión.")
            self.pedir_credenciales()
        except NutricionError as e:QtWidgets.QMessageBox.warning(self._ventana,"Error",e.obtener_mensaje())
