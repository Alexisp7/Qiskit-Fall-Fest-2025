# Black–Scholes en Qiskit

¿Cómo se puede representar con qubits la parte aleatoria del modelo de Black–Scholes? Este ejemplo reconstruye la idea del proyecto del Qiskit Fall Fest PUCP 2025 a partir de [mis apuntes](https://alexisfisteo.vercel.app/blackscholes.html). Es una reproducción didáctica posterior. Los parámetros y resultados numéricos corresponden a este ejemplo.

[Ver el cuaderno con resultados](./caminata.ipynb) · [Abrir en Colab](https://colab.research.google.com/github/Alexisp7/Qiskit-Fall-Fest-2025/blob/main/caminata.ipynb) · [Descargar el script](https://raw.githubusercontent.com/Alexisp7/Qiskit-Fall-Fest-2025/main/caminata.py)

## Ejecutar el ejemplo

En Colab, ejecuta las celdas de arriba abajo. La primera instala Qiskit. Para correr el script en tu equipo, usa Python 3.12 y descarga el repositorio con Git.

```bash
git clone https://github.com/Alexisp7/Qiskit-Fall-Fest-2025.git
cd Qiskit-Fall-Fest-2025
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python caminata.py
```

En Windows usa `py -3.12 -m venv .venv` y activa el entorno con `.venv\Scripts\Activate.ps1` en PowerShell. Después ejecuta los dos últimos comandos.

## Qué se calcula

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
