from datetime import date
from excepciones.nutricion_error import NutricionError
from modelo.enumeraciones import CategoriaAlimento,TipoComida,TipoNutriente
from modelo.informacion_nutricional import InformacionNutricional
from modelo.alimento import Alimento
from modelo.receta import Receta
from modelo.consumo import Consumo
from vista.vista import Vista

class VistaAlimentacion(Vista):
    OPCIONES=((9,"Ver catálogo"),(10,"Buscar alimento por nombre"),(11,"Listar por categoría"),
              (12,"Registrar alimento"),(13,"Registrar receta"),(14,"Modificar alimento"),(15,"Eliminar alimento"),
              (16,"Registrar consumo"),(17,"Modificar consumo"),(18,"Eliminar consumo"),
              (19,"Ver historial de consumos"),(20,"Ver resumen del día"))

    def mostrar(self)->None:
        activo=True
        while activo:
            opcion=self._leer_opcion("Alimentación y consumos",self._permitidas(self.OPCIONES))
            ca=self._principal.get_controlador_alimento()
            cc=self._principal.get_controlador_consumo()
            try:
                match opcion:
                    case 0:activo=False
                    case 9:self.mostrar_catalogo(ca.listar_alimentos())
                    case 10:self.mostrar_catalogo(ca.buscar_por_nombre(self._leer_texto("Texto a buscar")))
                    case 11:
                        categoria=self._pedir_campo(f"Categoría ({self._lista_enum(CategoriaAlimento)})",Alimento().validar_categoria)
                        self.mostrar_catalogo(ca.listar_por_categoria(categoria))
                    case 12:
                        ca.registrar_alimento(self.pedir_datos_alimento())
                        self.mostrar_mensaje("Alimento registrado.")
                    case 13:
                        ca.registrar_alimento(self.pedir_datos_receta())
                        self.mostrar_mensaje("Receta registrada.")
                    case 14:
                        existente=self._pedir_campo("Id del alimento",lambda v:ca.buscar_alimento(v.strip()))
                        id=existente.get_id()
                        ca.modificar_alimento(self.pedir_datos_receta(id) if isinstance(existente,Receta) else self.pedir_datos_alimento(id))
                        self.mostrar_mensaje("Alimento modificado.")
                    case 15:
                        ca.eliminar_alimento(self._leer_texto("Id del alimento a eliminar"))
                        self.mostrar_mensaje("Alimento eliminado.")
                    case 16:self.pedir_datos_consumo()
                    case 17:
                        id=self._elegir_persona()
                        id_consumo=self._leer_texto("Id del consumo")
                        cc.modificar_consumo(id,id_consumo,self._pedir_campo("Nuevos gramos",Consumo().validar_cantidad_gramos))
                        self.mostrar_mensaje("Consumo modificado.")
                    case 18:
                        cc.eliminar_consumo(self._elegir_persona(),self._leer_texto("Id del consumo"))
                        self.mostrar_mensaje("Consumo eliminado.")
                    case 19:
                        id=self._elegir_persona()
                        self.mostrar_historial(cc.obtener_historial(id,self._leer_fecha("Desde"),self._leer_fecha("Hasta")))
                    case 20:
                        id=self._elegir_persona()
                        self.mostrar_resumen_diario(cc.calcular_totales_del_dia(id,self._leer_fecha("Fecha")))
            except NutricionError as e:self.mostrar_error(e)

    def _pedir_cabecera(self,id,objeto):
        """Id (si es nuevo), nombre y categoría, comunes a alimento y receta."""
        existentes=list(map(lambda a:a.get_id(),self._principal.get_controlador_alimento().listar_alimentos()))
        id=id or self._pedir_campo("Id",lambda v:self._no_repetido(objeto.validar_id(v),existentes,"id"))
        nombre=self._pedir_campo("Nombre",objeto.validar_nombre)
        categoria=self._pedir_campo(f"Categoría ({self._lista_enum(CategoriaAlimento)})",objeto.validar_categoria)
        return id,nombre,categoria

    def pedir_datos_alimento(self,id=None)->Alimento:
        id,nombre,categoria=self._pedir_cabecera(id,Alimento())
        info=InformacionNutricional()
        valores=list(map(lambda n:self._pedir_campo(f"{n.name.capitalize()} por 100 g",getattr(info,"validar_"+n.value)),TipoNutriente))
        return Alimento(id,nombre,categoria,InformacionNutricional(*valores))

    def pedir_datos_receta(self,id=None)->Receta:
        id,nombre,categoria=self._pedir_cabecera(id,Receta())
        receta=Receta(id,nombre,categoria)
        ca=self._principal.get_controlador_alimento()
        agregando=True
        while agregando:
            ingrediente=self._pedir_campo("Id del ingrediente (vacío = terminar)",lambda v:ca.buscar_alimento(v.strip()) if v.strip() else None)
            if ingrediente is None and receta.get_ingredientes():agregando=False
            elif ingrediente is None:self.mostrar_mensaje("  La receta necesita al menos un ingrediente.")
            else:
                try:receta.agregar_ingrediente(ingrediente,self._pedir_campo("Gramos",receta.validar_gramos))
                except NutricionError as e:self.mostrar_error(e)
        return receta

    def mostrar_catalogo(self,alimentos:list[Alimento])->None:self._mostrar_lista(alimentos)

    def pedir_datos_consumo(self)->None:
        id=self._elegir_persona()
        cc=self._principal.get_controlador_consumo()
        ca=self._principal.get_controlador_alimento()
        c=Consumo()
        existentes=list(map(lambda x:x.get_id(),cc.obtener_historial(id,date.min,date.max)))
        id_consumo=self._pedir_campo("Id del consumo",lambda v:self._no_repetido(c.validar_id(v),existentes,"id"))
        fecha=self._pedir_campo("Fecha (AAAA-MM-DD, vacío = hoy)",lambda v:c.validar_fecha(v.strip() or date.today()))
        id_alimento=self._pedir_campo("Id del alimento",lambda v:ca.buscar_alimento(c.validar_id_alimento(v)).get_id())
        gramos=self._pedir_campo("Cantidad (g)",c.validar_cantidad_gramos)
        tipo=self._pedir_campo(f"Tipo de comida ({self._lista_enum(TipoComida)})",c.validar_tipo_comida)
        cc.registrar_consumo(id,Consumo(id_consumo,fecha,id_alimento,gramos,tipo))
        self.mostrar_mensaje("Consumo registrado.")

    def mostrar_historial(self,consumos:list[Consumo])->None:self._mostrar_lista(consumos)
    def mostrar_resumen_diario(self,totales:InformacionNutricional)->None:self.mostrar_mensaje(f"  {totales}")
