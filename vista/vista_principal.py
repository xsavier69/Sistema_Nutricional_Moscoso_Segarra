import sys
import traceback
from PyQt6 import QtCore,QtWidgets
from excepciones.nutricion_error import NutricionError
from modelo.enumeraciones import Rol
from vista.vista import Vista,BotonesConEnter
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


class VistaInicioSesion(BotonesConEnter,QtWidgets.QMainWindow,Ui_frmInicioSesion):
    rol=None

    def __init__(self,navegador):
        super().__init__()
        self.setupUi(self)
        self.navegador=navegador
        self.principal=navegador.principal
        for boton in self.findChildren(QtWidgets.QPushButton):boton.installEventFilter(self)

        self.btnIngresar.clicked.connect(self.iniciar_sesion)
        self.txtUsuario.returnPressed.connect(self.txtClave.setFocus)
        self.txtClave.returnPressed.connect(self.iniciar_sesion)
        self.btnCrearAdministrador.clicked.connect(lambda:self.abrir(VistaPersona))
        #la primera vez solo se crea el administrador
        hay_cuentas=bool(self.principal.controlador_persona.listar_personas())
        for control in (self.grpCredenciales,self.btnIngresar):control.setVisible(hay_cuentas)
        for control in (self.lblSinCuentas,self.btnCrearAdministrador):control.setVisible(not hay_cuentas)
        self.btnSalir.clicked.connect(self.close)
        self.actSalir.triggered.connect(self.close)
        self.actAyuda.triggered.connect(lambda:self.abrir(VistaAyuda))
        self.actAcercaDe.triggered.connect(lambda:self.abrir(VistaAcercaDe))

    def abrir(self,pantalla):
        nueva=pantalla(self)
        self.resize(nueva.width(),nueva.height()+self.menuBar().sizeHint().height())
        self.setCentralWidget(nueva)
        self.setWindowTitle(nueva.windowTitle())
        nueva.mostrar()

    def volver(self):self.navegador.pedir_credenciales()
    def cerrar_sesion(self):self.navegador.pedir_credenciales()
    def cuenta_creada(self,usuario):self.navegador.pedir_credenciales(usuario)

    def iniciar_sesion(self):
        try:
            self.principal.iniciar_sesion(self.txtUsuario.text().strip(),self.txtClave.text())
            self.navegador.abrir_menu()
        except NutricionError as e:QtWidgets.QMessageBox.warning(self,Vista.TITULO+" Error",e.obtener_mensaje())


class VistaMenu(QtWidgets.QMainWindow):
    """menú principal, cada opción se abre encima"""
    def __init__(self,navegador):
        super().__init__()
        self.setupUi(self)
        self.navegador=navegador
        self.principal=navegador.principal
        self.rol=self.principal.get_persona_activa().rol
        self.pantalla=None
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
        self.lblSesionActiva.setText(f"Sesión: {persona.nombre} ({persona.rol.name})")

    def procesar_opcion(self,pantalla):
        self.volver()
        self.pantalla=pantalla(self)
        self.pantalla.setParent(self,QtCore.Qt.WindowType.Window)
        self.pantalla.setWindowModality(QtCore.Qt.WindowModality.WindowModal)   #el menú queda atrás
        self.pantalla.move(self.geometry().center()-self.pantalla.rect().center())
        self.pantalla.show()
        try:self.pantalla.mostrar()
        except NutricionError as e:self.pantalla.mostrar_error(e)

    def volver(self):
        if self.pantalla:
            pantalla,self.pantalla=self.pantalla,None
            pantalla.close()
            pantalla.deleteLater()

    def cerrar_sesion(self):
        self.principal.cerrar_sesion()
        self.navegador.pedir_credenciales()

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
        respuesta=QtWidgets.QMessageBox.question(self,Vista.TITULO+" Confirmar","Se perderán los cambios no guardados. ¿Restaurar?")
        if respuesta==QtWidgets.QMessageBox.StandardButton.Yes:self.navegador.restaurar_respaldo()


class VistaPrincipal:
    def __init__(self,principal):
        self.principal=principal
        self.ventana=None

    def mostrar(self):
        self.aplicacion=QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
        #en modo oscuro no se leían las letras
        self.aplicacion.styleHints().setColorScheme(QtCore.Qt.ColorScheme.Light)
        #si algo falla se avisa sin cerrar, para no perder datos
        sys.excepthook=self._informar_fallo
        self.pedir_credenciales()
        error=self.principal.error_carga
        if error:
            pregunta=f"{error.obtener_mensaje()}\n¿Restaurar el respaldo?"
            if QtWidgets.QMessageBox.question(self.ventana,Vista.TITULO+" Datos dañados",pregunta)==QtWidgets.QMessageBox.StandardButton.Yes:
                self.restaurar_respaldo()
            if self.principal.error_carga:
                QtWidgets.QMessageBox.warning(self.ventana,Vista.TITULO+" Aviso","Para no borrar los archivos, lo que haga ahora no se guardará.")
        self.aplicacion.exec()

    def _informar_fallo(self,tipo,error,traza):
        traceback.print_exception(tipo,error,traza)
        QtWidgets.QMessageBox.critical(self.ventana,Vista.TITULO+" Error inesperado",str(error))

    def _cambiar_ventana(self,nueva):
        anterior=self.ventana
        self.ventana=nueva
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
        es_administrador=self.principal.get_persona_activa().rol==Rol.ADMINISTRADOR
        self._cambiar_ventana(VistaAdministrador(self) if es_administrador else VistaUsuario(self))

    def restaurar_respaldo(self):
        try:
            self.principal.restaurar_respaldo()
            QtWidgets.QMessageBox.information(self.ventana,Vista.TITULO+" Respaldo","Respaldo restaurado. Vuelva a iniciar sesión.")
            self.pedir_credenciales()
        except NutricionError as e:QtWidgets.QMessageBox.warning(self.ventana,Vista.TITULO+" Error",e.obtener_mensaje())
