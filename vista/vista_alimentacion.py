from datetime import date,timedelta
from excepciones.nutricion_error import NutricionError
from excepciones.dato_invalido_error import DatoInvalidoError
from modelo.enumeraciones import TipoNutriente
from modelo.informacion_nutricional import InformacionNutricional
from modelo.alimento import Alimento
from modelo.receta import Receta
from modelo.consumo import Consumo
from vista.vista import Vista
from vista.ventanas.frmCatalogo import Ui_frmCatalogo
from vista.ventanas.frmAlimento import Ui_frmAlimento
from vista.ventanas.frmReceta import Ui_frmReceta
from vista.ventanas.frmConsumo import Ui_frmConsumo

class VistaBusqueda(Vista):
    """Búsqueda y tabla comunes del catálogo y de la gestión de alimentos."""
    def mostrar(self):self.filtrar()

    def filtrar(self):
        alimentos=self._principal.get_controlador_alimento().buscar_por_nombre(self.txtBuscar.text())
        if self.cmbCategoriaBusqueda.currentIndex()>0:
            categoria=Alimento().validar_categoria(self.cmbCategoriaBusqueda.currentText())
            alimentos=list(filter(lambda a:a.get_categoria()==categoria,alimentos))
        self.mostrar_catalogo(alimentos)

    def limpiar_busqueda(self):
        self.txtBuscar.clear()
        self.cmbCategoriaBusqueda.setCurrentIndex(0)
        self.filtrar()

    def _fila(self,alimento):
        info=alimento.obtener_info_por_100g()
        fila=[alimento.get_id(),alimento.get_nombre(),alimento.get_categoria().name]
        for nutriente in TipoNutriente:fila.append(f"{info.obtener(nutriente):.1f}")
        return fila

    def mostrar_catalogo(self,alimentos):self._llenar_tabla(self.tblAlimentos,map(self._fila,alimentos))


class VistaCatalogo(VistaBusqueda,Ui_frmCatalogo):
    def __init__(self,ventana):
        super().__init__(ventana)
        self._conectar(self.btnBuscar,self.filtrar)
        self._conectar(self.btnLimpiar,self.limpiar_busqueda)


class VistaAlimento(VistaBusqueda,Ui_frmAlimento):
    def __init__(self,ventana):
        super().__init__(ventana)
        self._id=0
        self._cajas=(self.dspnCalorias,self.dspnProteinas,self.dspnCarbohidratos,self.dspnGrasas,
                     self.dspnAzucares,self.dspnFibra,self.dspnSodio)
        self._conectar(self.btnBuscar,self.filtrar)
        self._conectar(self.btnLimpiarBusqueda,self.limpiar_busqueda)
        self._conectar(self.btnLimpiar,self.limpiar)
        self._conectar(self.btnGuardar,self.pedir_datos_alimento)
        self._conectar(self.btnModificar,self.modificar)
        self._conectar(self.btnEliminar,self.eliminar)
        self.tblAlimentos.itemSelectionChanged.connect(self.cargar_seleccion)

    def limpiar(self):
        self._id=0
        self.tblAlimentos.clearSelection()
        self.lblIdValor.setText("(automático)")
        self.txtNombre.clear()
        self.cmbCategoria.setCurrentIndex(0)
        for caja in self._cajas:caja.setValue(0)

    def cargar_seleccion(self):
        elegido=self._celda_elegida(self.tblAlimentos)
        if elegido is None:return
        alimento=self._principal.get_controlador_alimento().buscar_alimento(int(elegido))
        self._id=alimento.get_id()
        self.lblIdValor.setText(elegido)
        self.txtNombre.setText(alimento.get_nombre())
        self.cmbCategoria.setCurrentText(alimento.get_categoria().name)
        info=alimento.obtener_info_por_100g()
        for caja,nutriente in zip(self._cajas,TipoNutriente):caja.setValue(info.obtener(nutriente))

    def _leer_alimento(self,id):
        a=Alimento()
        nombre=self._validar_campo(self.txtNombre,a.validar_nombre,self.txtNombre.text())
        categoria=self._validar_campo(self.cmbCategoria,a.validar_categoria,self.cmbCategoria.currentText())
        info=InformacionNutricional(self.dspnCalorias.value(),self.dspnProteinas.value(),self.dspnCarbohidratos.value(),
                                    self.dspnGrasas.value(),self.dspnAzucares.value(),self.dspnFibra.value(),self.dspnSodio.value())
        return Alimento(id,nombre,categoria,info)

    def pedir_datos_alimento(self):
        self._principal.get_controlador_alimento().registrar_alimento(self._leer_alimento(0))
        self._terminar("Alimento registrado.")

    def modificar(self):
        self._exigir_seleccion(self._id)
        ca=self._principal.get_controlador_alimento()
        if isinstance(ca.buscar_alimento(self._id),Receta):
            raise DatoInvalidoError("alimento","es una receta, modifíquela en Recetas")
        ca.modificar_alimento(self._leer_alimento(self._id))
        self._terminar("Alimento modificado.")

    def eliminar(self):
        self._exigir_seleccion(self._id)
        if not self._confirmar("¿Eliminar el alimento seleccionado?"):return
        self._principal.get_controlador_alimento().eliminar_alimento(self._id)
        self._terminar("Alimento eliminado.")

    def _terminar(self,mensaje):
        self.mostrar_mensaje(mensaje)
        self.limpiar()
        self.filtrar()


class VistaReceta(Vista,Ui_frmReceta):
    GRAMOS_INICIALES=100

    def __init__(self,ventana):
        super().__init__(ventana)
        self._id=0
        self._ingredientes={}   #id_alimento -> gramos
        self._conectar(self.btnLimpiar,self.limpiar)
        self._conectar(self.btnAgregar,self.agregar_ingrediente)
        self._conectar(self.btnQuitar,self.quitar_ingrediente)
        self._conectar(self.btnGuardar,self.pedir_datos_receta)
        self._conectar(self.btnModificar,self.modificar)
        self._conectar(self.btnEliminar,self.eliminar)
        self.cmbReceta.currentIndexChanged.connect(lambda:self._ejecutar(self.cargar_receta))

    def mostrar(self):
        self.limpiar()
        if not self._principal.get_controlador_alimento().listar_alimentos():
            self.mostrar_mensaje("Todavía no hay alimentos. Primero regístrelos en Alimentos.")

    def limpiar(self):
        self.dspnGramos.setValue(self.GRAMOS_INICIALES)
        alimentos=self._principal.get_controlador_alimento().listar_alimentos()
        recetas=filter(lambda a:isinstance(a,Receta),alimentos)
        self._llenar_combo(self.cmbIngrediente,map(lambda a:(a.get_nombre(),a.get_id()),alimentos))
        self._llenar_combo(self.cmbReceta,map(lambda a:(a.get_nombre(),a.get_id()),recetas))
        self._vaciar()

    def _vaciar(self):
        self._id=0
        self._ingredientes={}
        self.lblIdValor.setText("(automático)")
        self.txtNombre.clear()
        self.cmbCategoria.setCurrentIndex(0)
        self.mostrar_ingredientes()

    def cargar_receta(self):
        if self.cmbReceta.currentData() is None:return self._vaciar()
        receta=self._principal.get_controlador_alimento().buscar_alimento(self.cmbReceta.currentData())
        self._id=receta.get_id()
        self._ingredientes=receta.get_ingredientes()
        self.lblIdValor.setText(str(self._id))
        self.txtNombre.setText(receta.get_nombre())
        self.cmbCategoria.setCurrentText(receta.get_categoria().name)
        self.mostrar_ingredientes()

    def agregar_ingrediente(self):
        id=self._dato_elegido(self.cmbIngrediente,"ingrediente")
        if id==self._id:raise DatoInvalidoError("ingrediente","una receta no puede contenerse a sí misma")
        self._ingredientes[id]=self._ingredientes.get(id,0)+self.dspnGramos.value()
        self.mostrar_ingredientes()

    def quitar_ingrediente(self):
        elegido=self._celda_elegida(self.tblIngredientes)
        self._exigir_seleccion(elegido)
        del self._ingredientes[int(elegido)]
        self.mostrar_ingredientes()

    def mostrar_ingredientes(self):
        nombres={}
        for a in self._principal.get_controlador_alimento().listar_alimentos():nombres[a.get_id()]=a.get_nombre()
        self._llenar_tabla(self.tblIngredientes,map(lambda par:[par[0],nombres.get(par[0],"(eliminado)"),f"{par[1]:g}"],
                                                    self._ingredientes.items()))
        self.lblPesoTotal.setText(f"Peso total: {sum(self._ingredientes.values()):g} g")

    def _armar_receta(self,id):
        r=Receta()
        nombre=self._validar_campo(self.txtNombre,r.validar_nombre,self.txtNombre.text())
        categoria=self._validar_campo(self.cmbCategoria,r.validar_categoria,self.cmbCategoria.currentText())
        receta=Receta(id,nombre,categoria)
        buscar=self._principal.get_controlador_alimento().buscar_alimento
        for id_alimento,gramos in self._ingredientes.items():receta.agregar_ingrediente(buscar(id_alimento),gramos)
        return receta

    def pedir_datos_receta(self):
        self._principal.get_controlador_alimento().registrar_alimento(self._armar_receta(0))
        self._terminar("Receta registrada.")

    def modificar(self):
        self._exigir_seleccion(self._id)
        self._principal.get_controlador_alimento().modificar_alimento(self._armar_receta(self._id))
        self._terminar("Receta modificada.")

    def eliminar(self):
        self._exigir_seleccion(self._id)
        if not self._confirmar("¿Eliminar la receta seleccionada?"):return
        self._principal.get_controlador_alimento().eliminar_alimento(self._id)
        self._terminar("Receta eliminada.")

    def _terminar(self,mensaje):
        self.mostrar_mensaje(mensaje)
        self.limpiar()


class VistaConsumo(Vista,Ui_frmConsumo):
    GRAMOS_INICIALES=100

    def __init__(self,ventana):
        super().__init__(ventana)
        self._id=0
        self._consumo=None
        self.dtFecha.setMaximumDate(date.today())
        self._conectar(self.btnLimpiar,self.limpiar)
        self._conectar(self.btnBuscar,self._actualizar)
        self._conectar(self.btnGuardar,self.pedir_datos_consumo)
        self._conectar(self.btnModificar,self.modificar)
        self._conectar(self.btnEliminar,self.eliminar)
        self.cmbPersona.currentIndexChanged.connect(lambda:self._ejecutar(self._actualizar))
        self.dtFecha.dateChanged.connect(lambda:self._ejecutar(self._actualizar))
        self.tblConsumos.itemSelectionChanged.connect(self.cargar_seleccion)

    def mostrar(self):
        self._llenar_personas(self.cmbPersona)
        alimentos=self._principal.get_controlador_alimento().listar_alimentos()
        self._llenar_combo(self.cmbAlimento,map(lambda a:(a.get_nombre(),a.get_id()),alimentos))
        self.dtDesde.setDate(date.today()-timedelta(30))
        self.limpiar()
        self._actualizar()
        if not alimentos:self.mostrar_mensaje("Todavía no hay alimentos registrados; el administrador debe registrarlos.")

    def limpiar(self):
        self._id=0
        self.tblConsumos.clearSelection()
        self.lblIdValor.setText("(automático)")
        self.dtFecha.setDate(date.today())
        self.cmbAlimento.setCurrentIndex(0)
        self.cmbTipoComida.setCurrentIndex(0)
        self.dspnGramos.setValue(self.GRAMOS_INICIALES)

    def cargar_seleccion(self):
        elegido=self._celda_elegida(self.tblConsumos)
        if elegido is None:return
        historial=self._principal.get_controlador_consumo().obtener_historial(self.cmbPersona.currentData(),date.min,date.max)
        for consumo in historial:
            if consumo.get_id()==int(elegido):
                self._id=consumo.get_id()
                self._consumo=consumo
                self.lblIdValor.setText(elegido)
                #sin avisar del cambio de fecha: si no, la tabla se recarga y se pierde la fila elegida
                self.dtFecha.blockSignals(True)
                self.dtFecha.setDate(consumo.get_fecha())
                self.dtFecha.blockSignals(False)
                self.cmbAlimento.setCurrentIndex(self.cmbAlimento.findData(consumo.get_id_alimento()))
                self.cmbTipoComida.setCurrentText(consumo.get_tipo_comida().name)
                self.dspnGramos.setValue(consumo.get_cantidad_gramos())
                cc=self._principal.get_controlador_consumo()
                self.mostrar_resumen_diario(cc.calcular_totales_del_dia(self.cmbPersona.currentData(),consumo.get_fecha()))

    def pedir_datos_consumo(self):
        c=Consumo()
        id=self._dato_elegido(self.cmbPersona,"persona")
        fecha=self._validar_campo(self.dtFecha,c.validar_fecha,self.dtFecha.date().toPyDate())
        id_alimento=self._dato_elegido(self.cmbAlimento,"alimento")
        tipo=self._validar_campo(self.cmbTipoComida,c.validar_tipo_comida,self.cmbTipoComida.currentText())
        self._principal.get_controlador_consumo().registrar_consumo(id,Consumo(0,fecha,id_alimento,self.dspnGramos.value(),tipo))
        self._terminar("Consumo registrado.")

    def modificar(self):
        #de un consumo ya registrado solo se corrige la cantidad
        self._exigir_seleccion(self._id)
        c=self._consumo
        if (self.cmbAlimento.currentData()!=c.get_id_alimento() or self.cmbTipoComida.currentText()!=c.get_tipo_comida().name
                or self.dtFecha.date().toPyDate()!=c.get_fecha()):
            raise NutricionError("De un consumo registrado solo se modifica la cantidad. Para cambiar el alimento, "
                                 "la comida o la fecha, elimínelo y regístrelo de nuevo.")
        self._principal.get_controlador_consumo().modificar_consumo(self.cmbPersona.currentData(),self._id,self.dspnGramos.value())
        self._terminar("Cantidad modificada.")

    def eliminar(self):
        self._exigir_seleccion(self._id)
        if not self._confirmar("¿Eliminar el consumo seleccionado?"):return
        self._principal.get_controlador_consumo().eliminar_consumo(self.cmbPersona.currentData(),self._id)
        self._terminar("Consumo eliminado.")

    def _terminar(self,mensaje):
        self.mostrar_mensaje(mensaje)
        self._actualizar()

    def _actualizar(self):
        self._id=0   #al recargar la tabla ya no hay fila elegida
        self._consumo=None
        id=self.cmbPersona.currentData()
        if not id:return self.mostrar_historial([])
        cc=self._principal.get_controlador_consumo()
        self.mostrar_historial(cc.obtener_historial(id,self.dtDesde.date().toPyDate(),self.dtHasta.date().toPyDate()))
        self.mostrar_resumen_diario(cc.calcular_totales_del_dia(id,self.dtFecha.date().toPyDate()))

    def _fila(self,consumo):
        alimento=self._principal.get_controlador_alimento().buscar_alimento(consumo.get_id_alimento())
        calorias=consumo.calcular_nutrientes(alimento).obtener(TipoNutriente.CALORIAS)
        return [consumo.get_id(),consumo.get_fecha(),consumo.get_tipo_comida().name,alimento.get_nombre(),
                f"{consumo.get_cantidad_gramos():g}",f"{calorias:.1f}"]

    def mostrar_historial(self,consumos):self._llenar_tabla(self.tblConsumos,map(self._fila,consumos))
    def mostrar_resumen_diario(self,totales):self.lblResumenDiario.setText(str(totales).replace(" | ","\n"))
