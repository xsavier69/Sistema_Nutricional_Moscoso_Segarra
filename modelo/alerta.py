
class Alerta:
    def __init__(self,fecha,mensaje,gravedad,origen):
        self._fecha=fecha
        self._mensaje=mensaje
        self._gravedad=gravedad
        self._origen=origen

    def get_fecha(self):return self._fecha
    def get_mensaje(self):return self._mensaje
    def get_gravedad(self):return self._gravedad
    def get_origen(self):return self._origen

    def __str__(self):
        return f"{self._fecha} [gravedad {self._gravedad}] {self._origen}: {self._mensaje}"
