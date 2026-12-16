from enum import Enum,auto

class NivelActividad(Enum):
    SEDENTARIO=1.2
    LIGERO=1.375
    MODERADO=1.55
    INTENSO=1.725
    def obtener_factor(self):return self.value

class Rol(Enum):
    ADMINISTRADOR=auto()
    USUARIO=auto()

    def opciones_permitidas(self):
        """números de las opciones que ve cada rol"""
        todas=list(range(1,34))
        match self:
            case Rol.ADMINISTRADOR:return todas
            case Rol.USUARIO:return list(filter(lambda n:n not in (5,6,7,8,12,13,14,15,25,26,27,32,33),todas))

class TipoComida(Enum):
    DESAYUNO=auto()
    ALMUERZO=auto()
    CENA=auto()
    REFRIGERIO=auto()


class CategoriaAlimento(Enum):
    FRUTA=auto()
    VERDURA=auto()
    CEREAL=auto()
    PROTEINA=auto()
    LACTEO=auto()
    GRASA=auto()
    BEBIDA=auto()
    OTRO=auto()

class TipoNutriente(Enum):
    #el valor es el nombre del atributo en InformacionNutricional
    CALORIAS="calorias"
    PROTEINAS="proteinas"
    CARBOHIDRATOS="carbohidratos"
    GRASAS="grasas"
    AZUCARES="azucares"
    FIBRA="fibra"
    SODIO="sodio_mg"

class TipoObjetivoPeso(Enum):
    PERDER_PESO=auto()
    MANTENER_PESO=auto()
    GANAR_MASA_MUSCULAR=auto()

class TipoRegla(Enum):
    LIMITE_MAXIMO=auto()
    LIMITE_MINIMO=auto()
    BALANCE_CALORICO=auto()
    COMIDAS_MINIMAS=auto()
