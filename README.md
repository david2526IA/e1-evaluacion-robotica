# E1 · Evaluación estadística de políticas robóticas y cálculo del tamaño de muestra

[Abrir la demo](#abrir-la-demo-interactiva) · [Instalar la herramienta](#instalar-el-comando) · [Resultados de G14](G14.md) · [Ejemplo con LeRobot](LEROBOT.md)

Compara el rendimiento de controladores robóticos y estima cuántos ensayos necesitas para detectar una mejora. La interfaz muestra dos recogidas simuladas, desglosa los resultados por escenario y permite cambiar los supuestos del cálculo de potencia.

**Hallazgo en G14.** El control clásico con dos revisiones consiguió 78 depósitos de 108 y la política aprendida, 72. Las seis recogidas de diferencia corresponden a piezas rectangulares. Esta observación permite diseñar una prueba específica con geometrías nuevas.

| Requisitos | Interfaz | Datos admitidos |
|---|---|---|
| Python 3.11 o posterior · sin GPU | Navegador local · puerto 8745 | CSV de ensayos y JSON de LeRobot |

La herramienta de terminal utiliza la biblioteca estándar. La interfaz web añade Markdown. Ambas funcionan con los ejemplos incluidos, sin tener que instalar G14.

![Depósitos por condición y método en la simulación G14](datos/resultados.svg)

[Tabla accesible y análisis](G14.md) · Regenera la figura con `python3 grafica.py`.

## Abrir la demo interactiva

La demo incluye las fotografías de dos ejecuciones simuladas y los 324 registros de G14. Funciona sin robot, GPU ni instalación de G14. Necesitas Python 3.11 o posterior con venv. GitHub muestra el código y la documentación. La interfaz se ejecuta en tu ordenador.

```bash
git clone https://github.com/david2526IA/e1-evaluacion-robotica.git
cd e1-evaluacion-robotica
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-demo.txt
.venv/bin/python demo.py
```

En Windows, después de descargar y abrir la carpeta, usa PowerShell.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
.venv\Scripts\python.exe demo.py
```

Abre [la interfaz de E1](http://127.0.0.1:8745/) y deja la terminal abierta. Para detenerla pulsa Ctrl+C. Si el puerto está ocupado, añade `--puerto 8755` y abre la dirección que aparece en la terminal.

1. **Compara la recogida**. En la misma escena la imagen única termina con 1,90 mm de elevación. La política aprendida vuelve a mirar dos veces, eleva la pieza 77,63 mm y la deposita a 4,32 mm del destino.
2. **Revisa los 324 intentos**. Busca la fila rectangular y compara los 6 depósitos del control clásico con las dos revisiones frente a los 0 de la política aprendida. Los dos ejemplos de arriba no se suman al banco.
3. **Calcula cuántos ensayos necesitas**. Mantén un 30 % de discordancia y cambia la mejora de 10 a 15 puntos. Pulsa **Recalcular con E1**. Pasarás de 249 a 112 pares independientes. Es una hipótesis de planificación, no una conclusión sobre las seis semillas de G14.

Para mover el brazo, inicia [G14](https://github.com/david2526IA/g14-so101-pick-place-mujoco) en otra terminal. El enlace al puerto 8744 abre esa segunda aplicación. E1 analiza el banco incluido y no lee automáticamente los ciclos nuevos. Para analizar otra reserva usa el comando `e1 g14` con las rutas del CSV y del plan.

## Instalar el comando

Con Python 3.11 o posterior, ejecuta desde la raíz en Linux o macOS.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
e1 --help
e1 lerobot datos/lerobot_a.json datos/lerobot_b.json
```

En Windows activa el entorno con `.venv\Scripts\Activate.ps1`. Desde cualquier carpeta puedes usar el comando `e1` con las rutas de tus propios archivos. Los ejemplos y los informes están en el repositorio. Si prefieres ejecutar sin instalación, usa `python3 e1.py` en la raíz.

## Reproducir la entrega

Descomprime el paquete y abre una terminal en la carpeta que contiene este archivo. El primer comando comprueba la entrega. Los otros imprimen un informe en Markdown. Para guardarlo añade, por ejemplo, `> mi_informe.md` al final.

```bash
python3 -m unittest -v
python3 e1.py g14 datos/ciclos.csv datos/banco.toml
python3 e1.py pares sintetico.csv
python3 e1.py lerobot datos/lerobot_a.json datos/lerobot_b.json
python3 e1.py potencia --mejora 0.10 --discordancia 0.30
```

| Pregunta | Entrada y método | Resultado de ejemplo |
|---|---|---|
| ¿Qué ocurre al mover la pieza? | Registros de simulación agrupados por semilla | [G14](G14.md) |
| ¿Mejora B respecto de A? | Una escena por sesión independiente y dos intentos | [Piloto ficticio](informe.md) |
| ¿Cuántas sesiones necesito? | Diferencia mínima y frecuencia prevista de desacuerdos | [Plan de potencia](POTENCIA.md) |
| ¿Qué dicen dos evaluaciones LeRobot? | JSON por episodio o por tarea | [Ejemplo ficticio](LEROBOT.md) |

## 1. Entender el banco de simulación

Los archivos de datos proceden del commit `906f614590b904a9b7b7592074cc4fb817c1d81d` de G14, concretamente de `docs/evidencia/ciclos.csv` y `config/banco.toml`. E1 vuelve a analizar los registros guardados. Para generar trayectorias nuevas se necesita el simulador G14.

Cada semilla fija una variación de la escena. Se ensayan dos colores, nueve condiciones y tres métodos. El método de imagen única conserva el punto inicial. Los otros dos actualizan la posición a los 0,30 y 0,50 segundos mediante geometría o un regresor aprendido. G14 exige agarre con ambos dedos, elevación de al menos 25 mm, liberación y apoyo, error de destino de hasta 12 mm y desplazamiento del vecino de hasta 2 mm. E1 lee ese veredicto.

[El lector del banco](evaluacion_robotica/banco.py) comprueba que cada combinación aparezca una vez y que las semillas declaradas de desarrollo y entrenamiento estén separadas. Cuenta por separado abstenciones y otros fallos. Si se pierde la cámara, la imagen única sigue moviéndose y deposita 12 veces. Los otros métodos se retiran. Antes de elegir un controlador conviene decidir si continuar a ciegas es aceptable.

El análisis vuelve a seleccionar seis semillas con reemplazo y conserva todas las filas de cada semilla. Calcula la diferencia de tasas en las 6⁶ selecciones y toma los percentiles 2,5 y 97,5. Las seis semillas presentan diferencias idénticas. Por eso los extremos coinciden. Para explorar la variabilidad hacen falta escenas más diversas. Estos resultados describen la simulación.

## 2. Registrar un ensayo propio

Copia [la plantilla](sintetico.csv) y conserva la cabecera. Define antes qué cuenta como éxito y cómo registrar intervenciones. Restablece la escena entre intentos y alterna o sortea el orden. Incluye los fallos y las paradas. Cada sesión debe ser independiente de las demás.

| Campo | Qué guardar |
|---|---|
| sesion, par | Identificadores compartidos por las dos filas. Solo se admite un par por sesión. |
| politica, orden | Nombre estable de cada controlador y turno 1 o 2, sin repetir. |
| config, checkpoint_sha256 | Versión fija por política y huella de 64 dígitos hexadecimales cuando haya pesos. Deja la huella vacía si no hay pesos. |
| exito, segundos | 1 si cumple el criterio y 0 en otro caso. Duración finita no negativa con punto decimal. |
| fallo, clip | Escribe el motivo solo cuando falle. El vídeo es una referencia opcional. |

[El evaluador](evaluacion_robotica/evaluar.py) ordena alfabéticamente las políticas y resta la primera de la segunda. [Wilson](evaluacion_robotica/proporciones.py) ofrece un intervalo por tasa. Para comparar, McNemar cuenta únicamente los pares donde una política acierta y la otra falla. En el piloto B gana dos veces y A ninguna. Con dos desacuerdos es fácil observar esa diferencia por azar. El valor p de 0,5 no demuestra superioridad ni equivalencia.

Si se rechaza el CSV, corrige el registro de origen y repite el comando. No rellenes resultados ausentes como fracasos. Si varias escenas comparten sesión, no las renombres como independientes. El banco G14 tiene su propio análisis por bloques.

## 3. Planificar antes de medir

Estima la discordancia dividiendo los pares donde solo una política acierta entre todos los pares válidos de un piloto separado. Fija la mejora mínima que justifica el cambio. Para 10 puntos de mejora y 30 % de discordancia, se supone que B gana el 20 % de los pares, A el 10 % y empatan el 70 %.

[El cálculo](evaluacion_robotica/potencia.py) combina la probabilidad de cada número de desacuerdos con la de rechazar igualdad mediante McNemar bilateral al 5 %. La potencia es la probabilidad de detectar la mejora supuesta. Con 248 pares resulta 79,98 % y con 249 llega al 80,14 %. Es un ejemplo de diseño. Cambia los supuestos según tu piloto. Usa `--objetivo 0.90` para pedir 90 % o `--limite 2000` para explorar más pares, hasta 3000.

## 4. Importar evaluaciones de LeRobot

```bash
e1 lerobot ejecucion_A/eval_info.json ejecucion_B/eval_info.json > comparacion.md
```

El primer archivo corresponde a A y el segundo a B. [El importador](evaluacion_robotica/importador.py) reconoce dos estructuras de la revisión local de LeRobot `b8ad81bf397d59dda69ccfc7e74e847f0a9d4fbf`.

- **Por episodio**. El resultado de `eval_policy` contiene `per_episode`. Se cruza por `seed` y se exige un booleano `success`. Guarda una tarea por archivo y usa las mismas condiciones iniciales. El orden de las filas puede variar. [A](datos/lerobot_a.json) y [B](datos/lerobot_b.json) ilustran el formato mínimo.
- **Por tarea**. En el JSON agregado se consulta `per_task[].metrics.successes`. Se cruzan grupo e identificador de tarea y se exige el mismo número de observaciones. Como faltan las semillas, solo se muestran recuentos y tasas. Los totales ponderan cada episodio por igual.

El informe registra las huellas SHA-256 de los dos JSON. Conserva además las versiones del entorno y de los pesos. Si aparecen semillas repetidas, separa las tareas y comprueba el origen de cada repetición. No inventes semillas para forzar una comparación. [Pruebas del importador](test_importador.py).

## Alcance y verificación

La herramienta importa CSV y JSON y genera informes. La captura de vídeo, el control físico, la ejecución de políticas dentro de LeRobot y la planificación para sesiones con múltiples pares quedan fuera de esta versión. Los registros no permiten comprobar automáticamente que se restauró la escena ni que el entrenamiento real respetó la reserva.

[Pruebas del banco y la potencia](test_banco.py) · [Pruebas de pares](test_evaluar.py). Cubren reproducción, entradas inválidas, fugas declaradas, duplicados, sesiones incompletas y casos con solución conocida. Las funciones de Wilson y McNemar proceden de M5, revisión `91a72dc`.

## Procedencia y colaboración

El código estadístico adapta funciones de M5. El CSV y el plan de evaluación provienen de G14. Los ejemplos de pares y de LeRobot son ficticios. El paquete no redistribuye los modelos ni el código de LeRobot.

[Cómo contribuir](CONTRIBUTING.md) · [Cambios](CHANGELOG.md) · [Citación](CITATION.cff)

**Autor** [David (@david2526IA)](https://github.com/david2526IA)
