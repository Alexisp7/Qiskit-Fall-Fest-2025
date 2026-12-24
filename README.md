<p align="center"><img src="img/portada.png" alt="Black–Scholes con una caminata cuántica · Qiskit Fall Fest 2025 · 1.er lugar" width="100%"></p>

<p align="center">
<a href="hackathon/black_scholes_2025.ipynb"><b>Cuaderno</b></a> ·
<a href="hackathon/presentacion.pdf"><b>Presentación</b></a> ·
<a href="hackathon/notas.pdf"><b>Notas</b></a> ·
<a href="https://alexisfisteo.vercel.app/blackscholes.html"><b>Página del proyecto</b></a>
</p>

# Black–Scholes con una caminata cuántica

**Hackathon Qiskit Fall Fest 2025 · IBM Quantum · 1.er lugar (Track 1)**

Para valorar una opción financiera, el modelo de Black–Scholes promedia muchos futuros posibles del precio, cada uno empujado por ruido aleatorio. En este proyecto ese ruido no sale de un generador clásico, sino de un circuito cuántico: un qubit «moneda» con compuerta Hadamard decide en cada paso si un registro de 10 qubits suma o resta 1. Las posiciones que se miden, estandarizadas, reemplazan a las muestras gaussianas de una simulación de Monte Carlo, y con ellas se calcula el precio de una opción de compra (call) y una de venta (put).

## Resultados

Caminante de 10 qubits de posición, 10 pasos y 200 mediciones en el simulador de Qiskit Aer (semilla 2025). Opción europea con precio actual 100, precio de ejercicio 100, plazo de 5 años, tasa libre de riesgo del 2 % y volatilidad del 20 %.

Salida del cuaderno al ejecutarlo. «Lectura directa» es el cálculo tal como estaba en el hackathon; «lectura corregida» invierte el orden de los bits (ver [El cuaderno](#el-cuaderno)).

<p align="center"><img src="img/capturas/precios.png" alt="Salida del cuaderno: precios de call y put" width="70%"></p>

<p align="center">
<img src="img/capturas/histograma_original.png" alt="Histograma guardado en el cuaderno original del hackathon" width="45%">
<img src="img/capturas/posiciones.png" alt="Posiciones medidas al ejecutar el cuaderno" width="45%">
</p>
<p align="center"><sub>Izquierda: histograma guardado en el cuaderno original del hackathon. Derecha: las posiciones medidas al ejecutar el cuaderno, ya leídas con su signo.</sub></p>

<p align="center"><img src="img/capturas/inicios.png" alt="Distribución exacta con inicio |0⟩, inicio |1⟩ y las dos juntas" width="100%"></p>
<p align="center"><sub>Distribución exacta tras 10 pasos, generada con <a href="hackathon/distribucion_exacta.py"><code>hackathon/distribucion_exacta.py</code></a>. El cuaderno usa el primer caso.</sub></p>

- **Los circuitos son reversibles.** El contador de bajada es el inverso exacto del de subida: su producto es la identidad, comprobado en el cuaderno.
- **La moneda cuántica deja huella.** La moneda recibe la Hadamard en cada paso y es la misma en todos, así que las historias interfieren: la distribución no es la campana de una caminata clásica, sino que tiene dos picos, en −6 y +6. Con inicio |0⟩ → H, el pico de la izquierda concentra el 43,85 % (42,5 % medido en la corrida original del hackathon y 47,5 % en esta). Con inicio |1⟩ → H pasa lo mismo hacia la derecha. Juntando los dos inicios quedan dos picos iguales, de 26,27 % cada uno, y la media vuelve a 0. Es el comportamiento conocido del caminante de Hadamard ([Kempe, 2003](https://arxiv.org/abs/quant-ph/0303081)).
- **Con más pasos, los picos se separan.** En la celda «Modelo de caminante cuántico» del cuaderno original (17 qubits de posición, bloque repetido 80 veces (steps = 80), 2000 mediciones por inicio) los picos quedan cerca de ±56. Las medias son −20,8 con inicio |0⟩, +23,1 con inicio |1⟩ y +1,2 con los dos juntos. Con los inicios juntos, el promedio directo da 24,00 la call y 14,78 la put, pero no cumple la paridad put–call (C − P = 9,21, cuando debe ser 9,52). Por eso el precio se corrige reescalando S_T para que su valor esperado descontado sea S₀ (corrección martingala de Duan y Simonato, 1998). Así queda en call 24,21 y put 14,69, con C − P = 9,52, igual que Black–Scholes. Mezclando 70 % de campana clásica y 30 % de caminante corregido da 22,68 y 13,16, frente a 22,02 y 12,51 de Black–Scholes. Los pesos 70/30 son ilustrativos, no están calibrados. La curtosis del ruido cuántico es 1,36 (la normal tiene 3), así que los dos picos no son colas gruesas: se leen como movimientos grandes de tamaño acotado, parecidos a la distribución con dos picos antes de un anuncio de resultados ([Kachhara, Markin y Astha, 2023](https://arxiv.org/abs/2307.15718)). [Cuaderno ejecutado, con sus gráficas](hackathon/caminante_80_pasos.ipynb).
- **La forma de la distribución cambia el precio.** Estandarizar las posiciones iguala la media y la varianza, pero no la forma de dos picos. Por eso el precio con la lectura corregida sale por encima de la fórmula exacta, y no solo por tener 200 muestras. Es una prueba de concepto en simulador: no demuestra una ventaja cuántica.

## Cómo funciona

Láminas originales de la presentación del hackathon.

### 1. El objetivo: el precio de una opción

<p align="center"><img src="img/presentacion/01.jpg" width="49%"> <img src="img/presentacion/05.jpg" width="49%"></p>

El precio de una call es el pago esperado, descontado al presente: $C = e^{-rT}\,\mathbb{E}[\max(S_T - K, 0)]$. Se estima promediando muchos precios finales $S_T$ simulados.

### 2. El ruido browniano

<p align="center"><img src="img/presentacion/02.jpg" width="49%"> <img src="img/presentacion/03.jpg" width="49%"></p>
<p align="center"><img src="img/presentacion/04.jpg" width="60%"></p>

El precio sigue $dS_t = \mu S_t\,dt + \sigma S_t\,dW_t$. El término $W_t$ es un proceso de Wiener: una caminata aleatoria con pasos gaussianos. Cada camino de $W$ da un precio final distinto.

### 3. Sumar y restar con qubits

<p align="center"><img src="img/presentacion/06.jpg" width="49%"> <img src="img/presentacion/07.jpg" width="49%"></p>

Una cascada de compuertas Toffoli multicontroladas suma 1 al número guardado en el registro; su inversa resta 1. Controladas por la moneda, forman un paso del caminante.

### 4. La caminata en el registro

<p align="center"><img src="img/presentacion/08.jpg" width="49%"> <img src="img/presentacion/09.jpg" width="49%"></p>

El registro es un anillo: al bajar de 0 se pasa al valor más alto. Por eso la distribución medida aparece repartida entre los dos extremos del registro.

### 5. Medición

<p align="center"><img src="img/presentacion/10.jpg" width="85%"></p>

Histograma original de la presentación, con los resultados tal como los entrega Qiskit (sin invertir el orden de los bits).

## El cuaderno

1. Contadores de 3 qubits (suma y resta de 1) y sus matrices unitarias.
2. Un paso del caminante y muchos pasos.
3. Sumador y restador de N qubits con compuertas Toffoli multicontroladas.
4. Caminante de 10 qubits y lectura de las posiciones.
5. Precio de call y put, comparado con Monte Carlo clásico y con la fórmula exacta.

El cuaderno es el del hackathon, ordenado. Se corrigió la lectura de las posiciones: el sumador usa el qubit 0 como bit más significativo, al revés que Qiskit, y el original leía los resultados sin invertirlos.

```bash
pip install -r hackathon/requirements.txt
jupyter notebook hackathon/black_scholes_2025.ipynb
```

## Reproducción didáctica

¿Cómo se puede representar con qubits la parte aleatoria del modelo de Black–Scholes? Este ejemplo reconstruye la idea del proyecto del Qiskit Fall Fest PUCP 2025 a partir de [mis apuntes](https://alexisfisteo.vercel.app/blackscholes.html). Es una reproducción didáctica posterior. Los parámetros y resultados numéricos corresponden a este ejemplo.

[Ver el cuaderno con resultados](./caminata.ipynb) · [Descargar el script](https://raw.githubusercontent.com/Alexisp7/Qiskit-Fall-Fest-2025/main/caminata.py)

### Ejecutar el ejemplo

Para correr el script en tu equipo, usa Python 3.12 y descarga el repositorio con Git.

```bash
git clone https://github.com/Alexisp7/Qiskit-Fall-Fest-2025.git
cd Qiskit-Fall-Fest-2025
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python caminata.py
```

En Windows usa `py -3.12 -m venv .venv` y activa el entorno con `.venv\Scripts\Activate.ps1` en PowerShell. Después ejecuta los dos últimos comandos.

### Qué se calcula

Una moneda nueva por paso guarda el sentido del movimiento. Al sumar las probabilidades de las historias que llegan a una posición, aparece la misma distribución binomial que en una caminata clásica de pasos independientes. Una caminata coherente que reutilizara una sola moneda podría dar otra distribución.

El registro de posición tiene cuatro qubits y empieza en 8, que hace de origen. Tras seis pasos, los valores posibles van de 2 a 14. Restar 8 recupera el desplazamiento. El circuito se simula con un vector de estado. El programa verifica las siete probabilidades, su suma, la media y la varianza antes de calcular el precio.

Para una opción de compra europea sin dividendos se usa un precio inicial de 100, precio de ejercicio de 100, plazo de un año, tasa anual continua del 5 % y volatilidad anual del 20 %. Son datos ficticios. La simulación proporciona los pesos de los escenarios y Python calcula el pago medio descontado.

| Comprobación | Resultado |
| --- | ---: |
| Caminos que vuelven al origen | 20 de 64 |
| Probabilidad de volver al origen | 31,25 % |
| Precio con seis pasos | 10,493858 |
| Fórmula de Black–Scholes | 10,450584 |
| Diferencia absoluta antes del redondeo | 0,043275 |

La diferencia proviene de aproximar el movimiento browniano con seis pasos. El cuaderno muestra cómo cambia el resultado con una malla más fina mediante el cálculo binomial clásico. Esta simulación no demuestra una ventaja cuántica.

Para revisar las fórmulas, consulta las [notas del proyecto, secciones 3 y 4](https://alexisfisteo.vercel.app/arch/black_scholes.pdf) y la [fórmula de Black–Scholes de Ohio State, con dividendo cero](https://math.osu.edu/~ban.1/5632/black_scholes.pdf).
