NUTRIPLAN - COMO USARLO

/////////////////////////////////////////////////////////

INSTALAR EN OTRA COMPUTADORA (solo la primera vez)
  1. Instale Python 3.10 o superior (python.org). En el instalador marque
     "Add python.exe to PATH".
  2. Descargue el proyecto .zip abra una terminal en su carpeta.
  3. Cree el entorno e instale lo necesario:
      python -m venv .venv
      .venv\Scripts\python.exe -m pip install PyQt6 matplotlib
  La carpeta datos ya viene con datos de prueba y la cuenta admin.


ABRIR EL PROGRAMA
  En una terminal, dentro de la carpeta Sistema_Nutricional_Moscoso_Segarra:
      .venv\Scripts\python.exe main.py
  Cierre el programa con normalidad: los datos se guardan al salir.
  No lo abra dos veces a la vez (el ultimo en cerrarse borra los cambios del otro).

PRIMERA VEZ
  1. Si no hay cuentas, aparece el boton "Crear administrador".
  2. Llene sus datos, usuario (sin espacios) y clave (minimo 3 caracteres).
  3. Inicie sesion con ese usuario y clave.

CUENTA DE ADMINISTRADOR
  Para entrar como administrador use el usuario: admin   clave: 123
  (si borra la carpeta datos, creela primero con "Crear administrador").


---------------------------   ADMINISTRADOR  -------------------------------

Orden recomendado para empezar:

1. Personas: cree las cuentas.
   Llene las pestanas "Datos personales" y "Cuenta de usuario", elija el rol 
   y pulse Guardar. Para cambiar o borrar, seleccione la persona en la tabla
   y pulse Modificar o Eliminar. Siempre debe quedar un administrador.

2. Alimentos: registre nombre, categoria y valores por 100 g. Guardar.
   No se puede borrar un alimento usado en consumos o en una receta.

3. Recetas: ponga nombre y categoria, elija un ingrediente, sus gramos y
   pulse Agregar. Repita y pulse Guardar. Los nutrientes se calculan solos.

4. Reglas: avisos generales para todos (maximo o minimo de un nutriente,
   balance calorico o numero minimo de comidas) con gravedad de 1 a 5.

5. Respaldo: recupera los datos de la copia anterior.
   Se pierden los cambios que aun no se han guardado.

El administrador tambien puede hacer todo lo del usuario, para cualquier
persona, y ver el reporte "Cumplimiento de objetivos".


-----------------------  USUARIO  ----------------------------------

- Mi perfil: revise sus datos, IMC, metabolismo basal y calorias diarias.
  Cambie lo necesario y pulse Guardar (Deshacer descarta).

- Peso: elija la fecha, escriba el peso y pulse Guardar. Hagalo cada semana.

- Catalogo: busque alimentos por nombre o categoria.

- Consumos: elija fecha, alimento, gramos y tipo de comida; pulse Guardar.
  Debajo se ve el resumen del dia. De un consumo ya guardado solo se puede
  cambiar la cantidad; para lo demas, eliminelo y registrelo de nuevo.

- Objetivos: elija fechas y el tipo:
    * Nutricional: un nutriente entre un minimo y un maximo diario.
    * Peso: perder, mantener o ganar masa muscular, con peso meta y tolerancia.
  Pulse Guardar. Se crean solas las alertas para cumplirlo.
  Pulse Evaluar para ver su avance.
  Limites: bajar hasta 1 kg por semana y subir hasta 0,5 kg por semana.

- Alertas: elija una fecha y pulse Detectar.

- Reportes: elija el tipo, pulse Generar. Si aparece Graficar, muestra el
  grafico; Exportar guarda el reporte en un archivo de la carpeta reportes.
  Tipos: historial, dias sobre un umbral, consumo por categoria, promedio
  diario, evolucion de peso e IMC, balance de macronutrientes.

- Cerrar sesion o Salir desde el menu


NOTAS
  - Los decimales se pueden escribir con punto o coma
  - Las recomendaciones son orientativas y no reemplazan a un nutricionista
