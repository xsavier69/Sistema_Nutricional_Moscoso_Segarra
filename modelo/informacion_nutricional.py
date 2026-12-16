from modelo.conversiones import a_numero
from modelo.enumeraciones import TipoNutriente

class InformacionNutricional:
    def __init__(self,calorias=0,proteinas=0,carbohidratos=0,grasas=0,azucares=0,fibra=0,sodio_mg=0):
        self.calorias=calorias
        self.proteinas=proteinas
        self.carbohidratos=carbohidratos
        self.grasas=grasas
        self.azucares=azucares
        self.fibra=fibra
        self.sodio_mg=sodio_mg

    def validar_calorias(self,valor):return a_numero(valor,"calorías")
    def validar_proteinas(self,valor):return a_numero(valor,"proteínas")
    def validar_carbohidratos(self,valor):return a_numero(valor,"carbohidratos")
    def validar_grasas(self,valor):return a_numero(valor,"grasas")
    def validar_azucares(self,valor):return a_numero(valor,"azúcares")
    def validar_fibra(self,valor):return a_numero(valor,"fibra")
    def validar_sodio_mg(self,valor):return a_numero(valor,"sodio")

    def obtener(self,nutriente):return getattr(self,nutriente.value)

    #TipoNutriente va en el mismo orden que el constructor
    def sumar(self,otra):
        return InformacionNutricional(*map(lambda n:self.obtener(n)+otra.obtener(n),TipoNutriente))

    def escalar(self,factor):
        return InformacionNutricional(*map(lambda n:self.obtener(n)*factor,TipoNutriente))

    def __str__(self):
        return (f"{self.calorias:.1f} kcal | proteínas {self.proteinas:.1f} g | carbohidratos {self.carbohidratos:.1f} g | "
                f"grasas {self.grasas:.1f} g | azúcares {self.azucares:.1f} g | fibra {self.fibra:.1f} g | sodio {self.sodio_mg:.1f} mg")
