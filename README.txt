NUTRIPLAN
Para llevar lo que come cada persona y compararlo con lo que necesita.

COMO ABRIRLO
En una terminal, dentro de la carpeta del proyecto:

    .venv\Scripts\python.exe main.py

En otra computadora, la primera vez hay que tener Python 3.10 o superior e instalar:

    python -m venv .venv
    .venv\Scripts\python.exe -m pip install PyQt6 matplotlib

CUENTAS

    Usuario   Clave   Quien es          Tipo
    admin     123     Administrador     administrador
    Pablo     1234    Pablo Segarra     usuario
    jose      1234    Jose Moscoso      usuario

Los datos se guardan al cerrar el programa. No lo abra dos veces a la vez,
porque el ultimo que se cierra borra lo que hizo el otro.


SI ENTRA COMO ADMINISTRADOR

- Personas: crear, cambiar o borrar cuentas. Tiene que quedar al menos un administrador.
- Alimentos: nombre, categoria y valores por cada 100 g (o 100 ml).
- Recetas: se elige un ingrediente, la cantidad y Agregar. Sirve para cosas como leche con pan, arroz con pollo, entre otros. Los valores de la receta se calculan solos.
- Reglas: avisos para todos, por ejemplo un maximo de sodio al dia.
- Respaldo (menu Archivo): vuelve a la copia anterior. Lo que no se haya guardado se pierde.

Ademas puede hacer todo lo del usuario, para cualquier persona.


SI ENTRA COMO USUARIO

- Mi perfil: sus datos, IMC y calorias que necesita al dia.
- Peso (menu Seguimiento): anote su peso, de preferencia cada semana.
- Catalogo: buscar alimentos.
- Consumos: fecha, alimento, cantidad y comida. Las bebidas van en ml.
- Si se equivoco en algo que no sea la cantidad, borre el registro y hagalo otra vez.
- Objetivos: de un nutriente (minimo y maximo al dia) o de peso (bajar, mantener o ganar musculo). Al guardar se crean sus alertas.
- No deja bajar mas de 1 kg ni subir mas de 0,5 kg por semana.
- Alertas: elija una fecha y pulse Detectar.
- Reportes: elija uno y pulse Generar. Varios tienen grafico. Exportar lo guarda en la carpeta reportes.


Las recomendaciones son una guia, no reemplazan a un nutricionista.
