from datetime import date

class Alerta:
    def __init__(self,fecha:date,mensaje:str,gravedad:int,origen:str):
        self._fecha=fecha
        self._mensaje=mensaje
        self._gravedad=gravedad
        self._origen=origen

    def __str__(self):
        return f"{self._fecha} [gravedad {self._gravedad}] {self._origen}: {self._mensaje}"
