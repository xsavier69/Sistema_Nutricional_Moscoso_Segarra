
class Alerta:
    def __init__(self,fecha,mensaje,gravedad,origen):
        self.fecha=fecha
        self.mensaje=mensaje
        self.gravedad=gravedad
        self.origen=origen


    def __str__(self):
        return f"{self.fecha} [gravedad {self.gravedad}] {self.origen}: {self.mensaje}"
