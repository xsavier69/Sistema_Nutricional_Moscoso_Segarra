from datetime import date
from functools import reduce
from excepciones.dato_invalido_error import DatoInvalidoError
from excepciones.entidad_no_encontrada_error import EntidadNoEncontradaError
from modelo.conversiones import a_texto,a_numero,a_fecha,a_opcion
from modelo.enumeraciones import NivelActividad,Rol
from modelo.informacion_nutricional import InformacionNutricional

class Persona:
    LARGO_MINIMO_CLAVE=3
    #hasta dónde llega cada rango de IMC
    RANGOS_IMC=((18.5,"BAJO PESO"),(25,"NORMAL"),(30,"SOBREPESO"),(float("inf"),"OBESIDAD"))

    def __init__(self,id=0,nombre="",fecha_nacimiento=None,sexo="M",altura_cm=0,peso_actual_kg=0,nivel_actividad=NivelActividad.SEDENTARIO,nombre_usuario="",clave="",rol=Rol.USUARIO):
        self.id=id
        self.nombre=nombre
        self.fecha_nacimiento=fecha_nacimiento or date.today()
        self.sexo=sexo
        self.altura_cm=altura_cm
        self._peso_actual_kg=peso_actual_kg
        self.nivel_actividad=nivel_actividad
        self.nombre_usuario=nombre_usuario
        self.clave=clave
        self.rol=rol
        #se guarda el primer peso para que uno antiguo no pise al actual
        self._historial_peso={date.today():peso_actual_kg} if peso_actual_kg else {}
        self._consumos=[]
        self._objetivos=[]
        self._alertas=[]

    def get_peso_actual_kg(self):return self._peso_actual_kg
    def get_historial_peso(self):return dict(sorted(self._historial_peso.items()))
    def get_objetivos(self):return list(self._objetivos)

    def validar_nombre(self,valor):return a_texto(valor,"nombre")
    def validar_fecha_nacimiento(self,valor):
        fecha=a_fecha(valor,"fecha de nacimiento",permitir_futura=False)
        #mínimo un año, si no los cálculos no tienen sentido
        if (date.today()-fecha).days<365:raise DatoInvalidoError("fecha de nacimiento",str(valor))
        return fecha
    def validar_fecha_peso(self,valor):return a_fecha(valor,"fecha del peso",permitir_futura=False)
    def validar_sexo(self,valor):
        sexo=str(valor).strip().upper()
        if sexo not in ("M","F"):raise DatoInvalidoError("sexo",str(valor))
        return sexo
    def validar_altura_cm(self,valor):return a_numero(valor,"altura en cm",estricto=True)
    def validar_peso_actual_kg(self,valor):return a_numero(valor,"peso en kg",estricto=True)
    def validar_nivel_actividad(self,valor):return a_opcion(valor,NivelActividad,"nivel de actividad")
    def validar_nombre_usuario(self,valor):
        usuario=a_texto(valor,"nombre de usuario")
        if " " in usuario:raise DatoInvalidoError("nombre de usuario",usuario)
        return usuario
    def validar_clave(self,valor):
        clave=a_texto(valor,"clave")
        if len(clave)<self.LARGO_MINIMO_CLAVE:raise DatoInvalidoError("clave","*"*len(clave))
        return clave
    def validar_rol(self,valor):return a_opcion(valor,Rol,"rol")

    def validar(self):
        self.validar_nombre(self.nombre)
        self.validar_fecha_nacimiento(self.fecha_nacimiento)
        self.validar_sexo(self.sexo)
        self.validar_altura_cm(self.altura_cm)
        self.validar_peso_actual_kg(self._peso_actual_kg)
        self.validar_nivel_actividad(self.nivel_actividad)
        self.validar_nombre_usuario(self.nombre_usuario)
        self.validar_clave(self.clave)
        self.validar_rol(self.rol)

    def calcular_edad(self):
        hoy=date.today()
        edad=hoy.year-self.fecha_nacimiento.year
        #si todavía no cumple años se resta uno
        if (hoy.month,hoy.day)<(self.fecha_nacimiento.month,self.fecha_nacimiento.day):edad-=1
        return edad

    def calcular_imc(self,peso_kg=None):return (peso_kg or self._peso_actual_kg)/(self.altura_cm/100)**2
    def clasificar_imc(self,imc):
        for limite,rango in self.RANGOS_IMC:
            if imc<limite:return rango

    def calcular_metabolismo_basal(self):  #Mifflin-St Jeor
        base=10*self._peso_actual_kg+6.25*self.altura_cm-5*self.calcular_edad()
        return base+(5 if self.sexo=="M" else -161)

    def calcular_calorias_diarias(self):
        return self.calcular_metabolismo_basal()*self.nivel_actividad.obtener_factor()

    def registrar_peso(self,fecha,peso_kg):
        fecha=self.validar_fecha_peso(fecha)
        self._historial_peso[fecha]=self.validar_peso_actual_kg(peso_kg)
        self._peso_actual_kg=self._historial_peso[max(self._historial_peso)]

    def conservar_registros(self,anterior):
        """pasa los registros de la versión anterior"""
        self._historial_peso=dict(anterior._historial_peso)
        if self._peso_actual_kg!=anterior._peso_actual_kg:
            self._historial_peso[date.today()]=self._peso_actual_kg
        self._consumos=anterior._consumos
        self._objetivos=anterior._objetivos
        self._alertas=anterior._alertas

    def agregar_consumo(self,consumo):
        self._consumos.append(consumo)
        self.numerar_consumos()
    def eliminar_consumo(self,id_consumo):
        self._consumos=list(filter(lambda c:c.id!=id_consumo,self._consumos))
        self.numerar_consumos()
    def numerar_consumos(self):
        #van del 1 en adelante según la fecha, sin saltos
        self._consumos.sort(key=lambda c:c.fecha)
        for numero,consumo in enumerate(self._consumos,1):consumo.id=numero

    def buscar_consumo(self,id_consumo):
        for consumo in self._consumos:
            if consumo.id==id_consumo:return consumo
        raise EntidadNoEncontradaError("consumo",id_consumo)

    def obtener_consumos(self,desde,hasta):
        return sorted(filter(lambda c:desde<=c.fecha<=hasta,self._consumos),key=lambda c:c.fecha)

    def calcular_totales_del_dia(self,fecha,buscar_alimento):
        return reduce(lambda total,c:total.sumar(c.calcular_nutrientes(buscar_alimento(c.id_alimento))),
                      self.obtener_consumos(fecha,fecha),InformacionNutricional())

    def contar_comidas(self,fecha):
        return len(set(map(lambda c:c.tipo_comida,self.obtener_consumos(fecha,fecha))))

    def agregar_objetivo(self,objetivo):self._objetivos.append(objetivo)
    def eliminar_objetivo(self,id_objetivo):
        self._objetivos=list(filter(lambda o:o.id!=id_objetivo,self._objetivos))
    def get_alertas(self):return sorted(self._alertas,key=lambda a:a.fecha)
    def eliminar_alertas(self,fecha):
        self._alertas=list(filter(lambda a:a.fecha!=fecha,self._alertas))
    def agregar_alerta(self,alerta):
        #para no repetir alertas
        if str(alerta) not in map(str,self._alertas):self._alertas.append(alerta)

    def __str__(self):
        return (f"[{self.id}] {self.nombre} @{self.nombre_usuario} {self.rol.name} ({self.sexo}, {self.calcular_edad()} años) {self.altura_cm:g} cm, {self._peso_actual_kg:g} kg, "
                f"{self.nivel_actividad.name} | IMC {self.calcular_imc():.1f} | metabolismo basal {self.calcular_metabolismo_basal():.0f} kcal | "
                f"calorías diarias {self.calcular_calorias_diarias():.0f} kcal")
