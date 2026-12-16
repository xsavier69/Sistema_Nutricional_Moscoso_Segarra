import os
from controlador.controlador_principal import ControladorPrincipal

if __name__=="__main__":
    #datos y reportes se buscan junto a main.py, se abra desde donde se abra
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    ControladorPrincipal().iniciar()
