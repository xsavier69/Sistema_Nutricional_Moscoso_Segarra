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
    """búsqueda y tabla de alimentos"""
    def mostrar(self):self.filtrar()

    def filtrar(self):
        alimentos=self.principal.controlador_alimento.buscar_por_nombre(self.txtBuscar.text())
        if self.cmbCategoriaBusqueda.currentIndex()>0:
            categoria=Alimento().validar_categoria(self.cmbCategoriaBusqueda.currentText())
            alimentos=list(filter(lambda a:a.categoria==categoria,alimentos))
        self.mostrar_catalogo(alimentos)

    def limpiar_busqueda(self):
        self.txtBuscar.clear()
        self.cmbCategoriaBusqueda.setCurrentIndex(0)
        self.filtrar()

    def _fila(self,alimento):
        info=alimento.obtener_info_por_100g()
        fila=[alimento.id,alimento.nombre,alimento.categoria.name]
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
        self.id_elegido=0
        self.cajas=(self.dspnCalorias,self.dspnProteinas,self.dspnCarbohidratos,self.dspnGrasas,
                     self.dspnAzucares,self.dspnFibra,self.dspnSodio)
        self._conectar(self.btnBuscar,self.filtrar)
        self._conectar(self.btnLimpiarBusqueda,self.limpiar_busqueda)
        self._conectar(self.btnLimpiar,self.limpiar)
        self._conectar(self.btnGuardar,self.pedir_datos_alimento)
        self._conectar(self.btnModificar,self.modificar)
        self._conectar(self.btnEliminar,self.eliminar)
        self.tblAlimentos.itemSelectionChanged.connect(self.cargar_seleccion)

    def limpiar(self):
        self.id_elegido=0
        self.tblAlimentos.clearSelection()
        self.lblIdValor.setText("(automático)")
        self.txtNombre.clear()
        self.cmbCategoria.setCurrentIndex(0)
        for caja in self.cajas:caja.setValue(0)

    def cargar_seleccion(self):
        elegido=self._celda_elegida(self.tblAlimentos)
        if elegido is None:return
        alimento=self.principal.controlador_alimento.buscar_alimento(int(elegido))
        self.id_elegido=alimento.id
        self.lblIdValor.setText(elegido)
        self.txtNombre.setText(alimento.nombre)
        self.cmbCategoria.setCurrentText(alimento.categoria.name)
        info=alimento.obtener_info_por_100g()
        for caja,nutriente in zip(self.cajas,TipoNutriente):caja.setValue(info.obtener(nutriente))

    def _leer_alimento(self,id):
        a=Alimento()
        nombre=self._validar_campo(self.txtNombre,a.validar_nombre,self.txtNombre.text())
        categoria=self._validar_campo(self.cmbCategoria,a.validar_categoria,self.cmbCategoria.currentText())
        info=InformacionNutricional(self.dspnCalorias.value(),self.dspnProteinas.value(),self.dspnCarbohidratos.value(),
                                    self.dspnGrasas.value(),self.dspnAzucares.value(),self.dspnFibra.value(),self.dspnSodio.value())
        return Alimento(id,nombre,categoria,info)

    def pedir_datos_alimento(self):
        self.principal.controlador_alimento.registrar_alimento(self._leer_alimento(0))
        self._terminar("Alimento registrado.")

    def modificar(self):
        self._exigir_seleccion(self.id_elegido)
        ca=self.principal.controlador_alimento
        if isinstance(ca.buscar_alimento(self.id_elegido),Receta):
            raise DatoInvalidoError("alimento","es una receta, modifíquela en Recetas")
        ca.modificar_alimento(self._leer_alimento(self.id_elegido))
        self._terminar("Alimento modificado.")

    def eliminar(self):
        self._eliminar(self.id_elegido,"¿Eliminar el alimento seleccionado?",
                       self.principal.controlador_alimento.eliminar_alimento,"Alimento eliminado.")

    def refrescar(self):
        self.limpiar()
        self.filtrar()


class VistaReceta(Vista,Ui_frmReceta):
    GRAMOS_INICIALES=100

    def __init__(self,ventana):
        super().__init__(ventana)
        self.id_elegido=0
        self.ingredientes={}   #id_alimento -> gramos
        self._conectar(self.btnLimpiar,self.limpiar)
        self._conectar(self.btnAgregar,self.agregar_ingrediente)
        self._conectar(self.btnQuitar,self.quitar_ingrediente)
        self._conectar(self.btnGuardar,self.pedir_datos_receta)
        self._conectar(self.btnModificar,self.modificar)
        self._conectar(self.btnEliminar,self.eliminar)
        self.cmbIngrediente.currentIndexChanged.connect(lambda:self._poner_unidad(self.cmbIngrediente,self.dspnGramos))
        self.cmbReceta.currentIndexChanged.connect(lambda:self._ejecutar(self.cargar_receta))

    def mostrar(self):
        self.limpiar()
        if not self.principal.controlador_alimento.listar_alimentos():
            self.mostrar_mensaje("Todavía no hay alimentos. Primero regístrelos en Alimentos.")

    def limpiar(self):
        self.dspnGramos.setValue(self.GRAMOS_INICIALES)
        alimentos=self.principal.controlador_alimento.listar_alimentos()
        recetas=filter(lambda a:isinstance(a,Receta),alimentos)
        self._llenar_nombres(self.cmbIngrediente,alimentos)
        self._llenar_nombres(self.cmbReceta,recetas)
        self._vaciar()

    def _vaciar(self):
        self.id_elegido=0
        self.ingredientes={}
        self.lblIdValor.setText("(automático)")
        self.txtNombre.clear()
        self.cmbCategoria.setCurrentIndex(0)
        self.mostrar_ingredientes()

    def cargar_receta(self):
        if self.cmbReceta.currentData() is None:return self._vaciar()
        receta=self.principal.controlador_alimento.buscar_alimento(self.cmbReceta.currentData())
        self.id_elegido=receta.id
        self.ingredientes=receta.get_ingredientes()
        self.lblIdValor.setText(str(self.id_elegido))
        self.txtNombre.setText(receta.nombre)
        self.cmbCategoria.setCurrentText(receta.categoria.name)
        self.mostrar_ingredientes()

    def agregar_ingrediente(self):
        id=self._dato_elegido(self.cmbIngrediente,"ingrediente")
        if id==self.id_elegido:raise DatoInvalidoError("ingrediente","una receta no puede contenerse a sí misma")
        self.ingredientes[id]=self.ingredientes.get(id,0)+self.dspnGramos.value()
        self.mostrar_ingredientes()

    def quitar_ingrediente(self):
        elegido=self._celda_elegida(self.tblIngredientes)
        self._exigir_seleccion(elegido)
        del self.ingredientes[int(elegido)]
        self.mostrar_ingredientes()

    def mostrar_ingredientes(self):
        buscar=self.principal.controlador_alimento.buscar_alimento
        filas=[]
        for id,gramos in self.ingredientes.items():
            alimento=buscar(id)
            filas.append([id,alimento.nombre,f"{gramos:g} {alimento.unidad()}"])
        self._llenar_tabla(self.tblIngredientes,filas)
        self.lblPesoTotal.setText(f"Peso total: {sum(self.ingredientes.values()):g} g")

    def _armar_receta(self,id):
        r=Receta()
        nombre=self._validar_campo(self.txtNombre,r.validar_nombre,self.txtNombre.text())
        categoria=self._validar_campo(self.cmbCategoria,r.validar_categoria,self.cmbCategoria.currentText())
        receta=Receta(id,nombre,categoria)
        buscar=self.principal.controlador_alimento.buscar_alimento
        for id_alimento,gramos in self.ingredientes.items():receta.agregar_ingrediente(buscar(id_alimento),gramos)
        return receta

    def pedir_datos_receta(self):
        self.principal.controlador_alimento.registrar_alimento(self._armar_receta(0))
        self._terminar("Receta registrada.")

    def modificar(self):
        self._exigir_seleccion(self.id_elegido)
        self.principal.controlador_alimento.modificar_alimento(self._armar_receta(self.id_elegido))
        self._terminar("Receta modificada.")

    def eliminar(self):
        self._eliminar(self.id_elegido,"¿Eliminar la receta seleccionada?",
                       self.principal.controlador_alimento.eliminar_alimento,"Receta eliminada.")

    def refrescar(self):self.limpiar()


class VistaConsumo(Vista,Ui_frmConsumo):
    GRAMOS_INICIALES=100

    def __init__(self,ventana):
        super().__init__(ventana)
        self.id_elegido=0
        self.consumo=None
        self.dtFecha.setMaximumDate(date.today())
        self._conectar(self.btnLimpiar,self.limpiar)
        self._conectar(self.btnBuscar,self._actualizar)
        self._conectar(self.btnGuardar,self.pedir_datos_consumo)
        self._conectar(self.btnModificar,self.modificar)
        self._conectar(self.btnEliminar,self.eliminar)
        self.cmbPersona.currentIndexChanged.connect(lambda:self._ejecutar(self._actualizar))
        self.dtFecha.dateChanged.connect(lambda:self._ejecutar(self._actualizar))
        self.tblConsumos.itemSelectionChanged.connect(self.cargar_seleccion)
        self.cmbAlimento.currentIndexChanged.connect(lambda:self._poner_unidad(self.cmbAlimento,self.dspnGramos))

    def mostrar(self):
        self._llenar_personas(self.cmbPersona)
        alimentos=self.principal.controlador_alimento.listar_alimentos()
        self._llenar_nombres(self.cmbAlimento,alimentos)
        self.dtDesde.setDate(date.today()-timedelta(30))
        self.limpiar()
        self._actualizar()
        if not alimentos:self.mostrar_mensaje("Todavía no hay alimentos registrados; el administrador debe registrarlos.")

    def limpiar(self):
        self.id_elegido=0
        self.tblConsumos.clearSelection()
        self.lblIdValor.setText("(automático)")
        self.dtFecha.setDate(date.today())
        self.cmbAlimento.setCurrentIndex(0)
        self.cmbTipoComida.setCurrentIndex(0)
        self.dspnGramos.setValue(self.GRAMOS_INICIALES)

    def cargar_seleccion(self):
        elegido=self._celda_elegida(self.tblConsumos)
        if elegido is None:return
        historial=self.principal.controlador_consumo.obtener_historial(self.cmbPersona.currentData(),date.min,date.max)
        for consumo in historial:
            if consumo.id==int(elegido):
                self.id_elegido=consumo.id
                self.consumo=consumo
                self.lblIdValor.setText(elegido)
                #se bloquea para que la tabla no se recargue y se pierda la fila
                self.dtFecha.blockSignals(True)
                self.dtFecha.setDate(consumo.fecha)
                self.dtFecha.blockSignals(False)
                self.cmbAlimento.setCurrentIndex(self.cmbAlimento.findData(consumo.id_alimento))
                self.cmbTipoComida.setCurrentText(consumo.tipo_comida.name)
                self.dspnGramos.setValue(consumo.get_cantidad_gramos())
                cc=self.principal.controlador_consumo
                self.mostrar_resumen_diario(cc.calcular_totales_del_dia(self.cmbPersona.currentData(),consumo.fecha))

    def pedir_datos_consumo(self):
        c=Consumo()
        id=self._dato_elegido(self.cmbPersona,"persona")
        fecha=self._validar_campo(self.dtFecha,c.validar_fecha,self.dtFecha.date().toPyDate())
        id_alimento=self._dato_elegido(self.cmbAlimento,"alimento")
        tipo=self._validar_campo(self.cmbTipoComida,c.validar_tipo_comida,self.cmbTipoComida.currentText())
        self.principal.controlador_consumo.registrar_consumo(id,Consumo(0,fecha,id_alimento,self.dspnGramos.value(),tipo))
        self._terminar("Consumo registrado.")

    def modificar(self):
        #solo se corrige la cantidad
        self._exigir_seleccion(self.id_elegido)
        c=self.consumo
        if (self.cmbAlimento.currentData()!=c.id_alimento or self.cmbTipoComida.currentText()!=c.tipo_comida.name
                or self.dtFecha.date().toPyDate()!=c.fecha):
            raise NutricionError("De un consumo registrado solo se modifica la cantidad. Para cambiar el alimento, "
                                 "la comida o la fecha, elimínelo y regístrelo de nuevo.")
        self.principal.controlador_consumo.modificar_consumo(self.cmbPersona.currentData(),self.id_elegido,self.dspnGramos.value())
        self._terminar("Cantidad modificada.")

    def eliminar(self):
        self._eliminar(self.id_elegido,"¿Eliminar el consumo seleccionado?",self._borrar,"Consumo eliminado.")

    def _borrar(self,id):
        self.principal.controlador_consumo.eliminar_consumo(self.cmbPersona.currentData(),id)

    def refrescar(self):self._actualizar()

    def _actualizar(self):
        self.id_elegido=0   #al recargar ya no hay fila elegida
        self.consumo=None
        id=self.cmbPersona.currentData()
        if not id:return self.mostrar_historial([])
        cc=self.principal.controlador_consumo
        self.mostrar_historial(cc.obtener_historial(id,self.dtDesde.date().toPyDate(),self.dtHasta.date().toPyDate()))
        self.mostrar_resumen_diario(cc.calcular_totales_del_dia(id,self.dtFecha.date().toPyDate()))

    def _fila(self,consumo):
        alimento=self.principal.controlador_alimento.buscar_alimento(consumo.id_alimento)
        calorias=consumo.calcular_nutrientes(alimento).obtener(TipoNutriente.CALORIAS)
        return [consumo.id,consumo.fecha,consumo.tipo_comida.name,alimento.nombre,
                f"{consumo.get_cantidad_gramos():g} {alimento.unidad()}",f"{calorias:.1f}"]

    def mostrar_historial(self,consumos):self._llenar_tabla(self.tblConsumos,map(self._fila,consumos))
    def mostrar_resumen_diario(self,totales):self.lblResumenDiario.setText(str(totales).replace(" | ","\n"))
