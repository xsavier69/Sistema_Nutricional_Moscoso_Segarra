from datetime import date
from modelo.persona import Persona
from vista.vista import Vista
from vista.ventanas.frmPersona import Ui_frmPersona
from vista.ventanas.frmPerfil import Ui_frmPerfil
from vista.ventanas.frmPeso import Ui_frmPeso

class VistaDatosPersona(Vista):
    """Campos comunes de las pantallas Personas y Mi perfil."""
    def _leer_persona(self,id,rol):
        p=Persona()
        nombre=self._validar_campo(self.txtNombre,p.validar_nombre,self.txtNombre.text())
        nacimiento=self._validar_campo(self.dtFechaNacimiento,p.validar_fecha_nacimiento,self.dtFechaNacimiento.date().toPyDate())
        sexo="M" if self.rbtMasculino.isChecked() else "F"
        nivel=self._validar_campo(self.cmbNivelActividad,p.validar_nivel_actividad,self.cmbNivelActividad.currentText())
        usuario=self._validar_campo(self.txtNombreUsuario,p.validar_nombre_usuario,self.txtNombreUsuario.text())
        clave=self._validar_campo(self.txtClave,p.validar_clave,self.txtClave.text())
        return Persona(id,nombre,nacimiento,sexo,self.dspnAltura.value(),self.dspnPeso.value(),nivel,usuario,clave,rol)

    def _cargar_persona(self,persona):
        self.lblIdValor.setText(str(persona.get_id()))
        self.txtNombre.setText(persona.get_nombre())
        self.dtFechaNacimiento.setDate(persona.get_fecha_nacimiento())
        self.rbtMasculino.setChecked(persona.get_sexo()=="M")
        self.rbtFemenino.setChecked(persona.get_sexo()=="F")
        self.dspnAltura.setValue(persona.get_altura_cm())
        self.dspnPeso.setValue(persona.get_peso_actual_kg())
        self.cmbNivelActividad.setCurrentText(persona.get_nivel_actividad().name)
        self.txtNombreUsuario.setText(persona.get_nombre_usuario())
        self.txtClave.setText(persona.get_clave())


class VistaPersona(VistaDatosPersona,Ui_frmPersona):
    def __init__(self,ventana):
        super().__init__(ventana)
        self._id=0
        self._conectar(self.btnNuevo,self.limpiar)
        self._conectar(self.btnLimpiar,self.limpiar)
        self._conectar(self.btnGuardar,self.pedir_datos_persona)
        self._conectar(self.btnModificar,self.modificar)
        self._conectar(self.btnEliminar,self.eliminar)
        self.tblPersonas.itemSelectionChanged.connect(self.cargar_seleccion)

    def mostrar(self):
        self.mostrar_personas(self._principal.get_controlador_persona().listar_personas())
        self.limpiar()

    def mostrar_personas(self,personas):
        self._llenar_tabla(self.tblPersonas,map(lambda p:[p.get_id(),p.get_nombre(),p.get_nombre_usuario(),p.get_rol().name,
                                                          p.calcular_edad(),f"{p.calcular_imc():.1f}"],personas))

    def limpiar(self):
        self._id=0
        self.tblPersonas.clearSelection()
        self.lblIdValor.setText("(automático)")
        for texto in (self.txtNombre,self.txtNombreUsuario,self.txtClave):texto.clear()
        self.dtFechaNacimiento.setDate(date.today())
        self.rbtMasculino.setChecked(True)
        self.dspnAltura.setValue(self.dspnAltura.minimum())
        self.dspnPeso.setValue(self.dspnPeso.minimum())
        self.cmbNivelActividad.setCurrentIndex(0)
        self.cmbRol.setCurrentIndex(0)
        #sin cuentas todavía: la primera es del administrador
        if not self._principal.get_controlador_persona().listar_personas():self.cmbRol.setCurrentText("ADMINISTRADOR")

    def cargar_seleccion(self):
        elegido=self._celda_elegida(self.tblPersonas)
        if elegido is None:return
        persona=self._principal.get_controlador_persona().buscar_persona(int(elegido))
        self._id=persona.get_id()
        self._cargar_persona(persona)
        self.cmbRol.setCurrentText(persona.get_rol().name)

    def _leer_con_rol(self,id):
        rol=self._validar_campo(self.cmbRol,Persona().validar_rol,self.cmbRol.currentText())
        return self._leer_persona(id,rol)

    def pedir_datos_persona(self):
        self._principal.get_controlador_persona().registrar_persona(self._leer_con_rol(0))
        self.mostrar_mensaje("Persona registrada.")
        self._actualizar()

    def modificar(self):
        self._exigir_seleccion(self._id)
        self._principal.get_controlador_persona().modificar_persona(self._leer_con_rol(self._id))
        self.mostrar_mensaje("Persona modificada.")
        self._actualizar()

    def eliminar(self):
        self._exigir_seleccion(self._id)
        if not self._confirmar("¿Eliminar la persona seleccionada?"):return
        self._principal.get_controlador_persona().eliminar_persona(self._id)
        self.mostrar_mensaje("Persona eliminada.")
        self._actualizar()

    def _actualizar(self):
        #primera cuenta, o la propia eliminada o con otro rol: se vuelve a iniciar sesión
        activa=self._principal.get_persona_activa()
        if activa is None or activa.get_rol()!=self._ventana.rol:self._ventana.cerrar_sesion()
        else:self.mostrar()


class VistaPerfil(VistaDatosPersona,Ui_frmPerfil):
    def __init__(self,ventana):
        super().__init__(ventana)
        self._conectar(self.btnGuardar,self.pedir_datos_persona)
        self._conectar(self.btnLimpiar,self.mostrar)

    def mostrar(self):
        persona=self._principal.get_persona_activa()
        self._cargar_persona(persona)
        self.lblEdadValor.setText(f"{persona.calcular_edad()} años")
        self.lblImcValor.setText(f"{persona.calcular_imc():.1f}")
        self.lblMetabolismoBasalValor.setText(f"{persona.calcular_metabolismo_basal():.0f} kcal")
        self.lblCaloriasDiariasValor.setText(f"{persona.calcular_calorias_diarias():.0f} kcal")

    def pedir_datos_persona(self):
        activa=self._principal.get_persona_activa()
        self._principal.get_controlador_persona().modificar_persona(self._leer_persona(activa.get_id(),activa.get_rol()))
        self.mostrar_mensaje("Perfil actualizado.")
        self._ventana.mostrar_sesion()
        self.mostrar()


class VistaPeso(Vista,Ui_frmPeso):
    def __init__(self,ventana):
        super().__init__(ventana)
        self._conectar(self.btnGuardar,self.pedir_peso)
        self._conectar(self.btnLimpiar,self.limpiar)
        self.cmbPersona.currentIndexChanged.connect(lambda:self._ejecutar(self._actualizar))

    def mostrar(self):
        self._llenar_personas(self.cmbPersona)
        self.limpiar()
        self._actualizar()

    def limpiar(self):
        self.dtFecha.setDate(date.today())
        self.dspnPeso.setValue(self.dspnPeso.minimum())

    def pedir_peso(self):
        id=self._dato_elegido(self.cmbPersona,"persona")
        fecha=self._validar_campo(self.dtFecha,Persona().validar_fecha_peso,self.dtFecha.date().toPyDate())
        self._principal.get_controlador_persona().registrar_peso(id,fecha,self.dspnPeso.value())
        self.mostrar_mensaje("Peso registrado.")
        self._actualizar()

    def _actualizar(self):
        id=self.cmbPersona.currentData()
        self.mostrar_evolucion_peso(self._principal.get_controlador_persona().obtener_evolucion_peso(id) if id else {})

    def mostrar_evolucion_peso(self,historial):
        self._llenar_tabla(self.tblEvolucionPeso,map(lambda par:[par[0],f"{par[1]:g}"],historial.items()))
