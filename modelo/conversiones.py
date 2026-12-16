import math
from datetime import date
from excepciones.dato_invalido_error import DatoInvalidoError

#conversiones comunes
def a_texto(valor,campo):
    texto=str(valor or "").strip()
    if not texto:raise DatoInvalidoError(campo,texto)
    return texto

def a_numero(valor,campo,minimo=0,estricto=False):
    try:numero=float(str(valor).strip().replace(",","."))
    except ValueError:raise DatoInvalidoError(campo,str(valor))
    if not math.isfinite(numero) or numero<minimo or (estricto and numero==minimo):
        raise DatoInvalidoError(campo,str(valor))
    return numero
def a_fecha(valor,campo,permitir_futura=True):
    if isinstance(valor,date):fecha=valor
    else:
        try:fecha=date.fromisoformat(str(valor).strip())
        except ValueError:raise DatoInvalidoError(campo,str(valor))
    if not permitir_futura and fecha>date.today():raise DatoInvalidoError(campo,str(valor))
    return fecha

def texto_fecha(fecha):return fecha.strftime("%d/%m/%Y")   #mismo formato que en las ventanas

def a_id(valor,campo="id"):
    texto=str(valor).strip()
    if not texto.isdigit() or int(texto)==0:raise DatoInvalidoError(campo,texto)
    return int(texto)

def siguiente_id(elementos):
    #el mayor id más uno
    return max(map(lambda e:e.id,elementos),default=0)+1

def a_opcion(valor,enumeracion,campo):
    #sirve el miembro, el nombre o el número
    if isinstance(valor,enumeracion):return valor
    texto=str(valor).strip().upper()
    for numero,miembro in enumerate(enumeracion,1):
        if texto in (miembro.name,str(numero)):return miembro
    raise DatoInvalidoError(campo,str(valor))
