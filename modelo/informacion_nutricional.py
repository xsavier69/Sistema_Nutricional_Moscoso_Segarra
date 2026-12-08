from modelo.conversiones import a_numero
from modelo.enumeraciones import TipoNutriente

class InformacionNutricional:
    def __init__(self,calorias=0,proteinas=0,carbohidratos=0,grasas=0,azucares=0,fibra=0,sodio_mg=0):
        self._calorias=calorias
        self._proteinas=proteinas
        self._carbohidratos=carbohidratos
        self._grasas=grasas
        self._azucares=azucares
        self._fibra=fibra
        self._sodio_mg=sodio_mg

    def validar_calorias(self,valor):return a_numero(valor,"calorías")
    def validar_proteinas(self,valor):return a_numero(valor,"proteínas")
    def validar_carbohidratos(self,valor):return a_numero(valor,"carbohidratos")
    def validar_grasas(self,valor):return a_numero(valor,"grasas")
    def validar_azucares(self,valor):return a_numero(valor,"azúcares")
    def validar_fibra(self,valor):return a_numero(valor,"fibra")
    def validar_sodio_mg(self,valor):return a_numero(valor,"sodio")

    def obtener(self,nutriente):return getattr(self,"_"+nutriente.value)

    def sumar(self,otra):
        return InformacionNutricional(self._calorias+otra._calorias,
            self._proteinas+otra._proteinas,
            self._carbohidratos+otra._carbohidratos,
            self._grasas+otra._grasas,
            self._azucares+otra._azucares,
            self._fibra+otra._fibra,
            self._sodio_mg+otra._sodio_mg)

    def escalar(self,factor):
        return InformacionNutricional(self._calorias*factor,
            self._proteinas*factor,
            self._carbohidratos*factor,
            self._grasas*factor,
            self._azucares*factor,
            self._fibra*factor,
            self._sodio_mg*factor)

    def __str__(self):
        return (f"{self._calorias:.1f} kcal | proteínas {self._proteinas:.1f} g | carbohidratos {self._carbohidratos:.1f} g | "
                f"grasas {self._grasas:.1f} g | azúcares {self._azucares:.1f} g | fibra {self._fibra:.1f} g | sodio {self._sodio_mg:.1f} mg")
