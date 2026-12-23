"""Una caminata de seis pasos en Qiskit y una opción de compra europea.

Reproducción didáctica posterior al Qiskit Fall Fest PUCP 2025.
Los parámetros son ilustrativos. El circuito simula la parte aleatoria.
El descuento y el cálculo del pago al vencimiento se hacen en Python.
"""

from math import comb, erf, exp, fsum, isclose, log, sqrt

from qiskit import QuantumCircuit, QuantumRegister
from qiskit.quantum_info import Statevector


# Caso de ejemplo. Tiempo en años y tasa anual con capitalización continua.
PASOS = 6
S0, K = 100.0, 100.0
T, R, SIGMA = 1.0, 0.05, 0.20


def paso(circuito, moneda, posicion):
    """Sumar 1 si la moneda es 1 y restar 1 si es 0, en aritmética modular."""
    # En Qiskit el bit 0 es el de menor peso. Primero se actualizan
    # los de mayor peso para conservar los controles del acarreo.
    for j in range(len(posicion) - 1, 0, -1):
        circuito.mcx([moneda, *posicion[:j]], posicion[j])
    circuito.cx(moneda, posicion[0])

    # Recorrer las mismas puertas en sentido opuesto resta una unidad.
    # Las dos X cambian el control de la moneda a 0 y lo restauran.
    circuito.x(moneda)
    circuito.cx(moneda, posicion[0])
    for j in range(1, len(posicion)):
        circuito.mcx([moneda, *posicion[:j]], posicion[j])
    circuito.x(moneda)


def caminata(n):
    """Conservar un qubit por paso para distinguir las historias del recorrido."""
    if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= 8:
        raise ValueError("Usa entre 1 y 8 pasos para esta simulación local.")
    ancho = (2 * n).bit_length()
    posicion = QuantumRegister(ancho, "x")
    monedas = QuantumRegister(n, "m")
    circuito = QuantumCircuit(posicion, monedas)
    # El centro deja espacio para n pasos en ambas direcciones sin dar la vuelta.
    centro = 1 << (ancho - 1)
    circuito.x(posicion[-1])
    for moneda in monedas:
        circuito.h(moneda)
        paso(circuito, moneda, posicion)
    return circuito, ancho, centro


def probabilidades(n):
    """Obtener la marginal de posición, sin ruido ni muestreo."""
    circuito, ancho, centro = caminata(n)
    estado = Statevector.from_instruction(circuito)
    p = estado.probabilities(qargs=list(range(ancho)))
    return {i - centro: float(valor) for i, valor in enumerate(p) if valor > 1e-12}


def binomial(n):
    """Ley de la suma de n pasos independientes con signos equiprobables."""
    return {2 * j - n: comb(n, j) / (2 ** n) for j in range(n + 1)}


def verificar(p, n):
    """Contrastar cada posición y sus momentos con una referencia independiente."""
    referencia = binomial(n)
    assert set(p) == set(referencia)
    assert all(isclose(p[x], ref, abs_tol=1e-10) for x, ref in referencia.items())
    assert isclose(fsum(p.values()), 1.0, abs_tol=1e-10)
    assert isclose(fsum(x * v for x, v in p.items()), 0.0, abs_tol=1e-10)
    assert isclose(fsum(x * x * v for x, v in p.items()), n, abs_tol=1e-10)


def call_discreta(p, n, s0=S0, k=K, t=T, r=R, sigma=SIGMA):
    """Aproximar W(T) por sqrt(T/n) X y descontar el pago medio de la call."""
    def pago(x):
        st = s0 * exp((r - 0.5 * sigma**2) * t + sigma * sqrt(t / n) * x)
        return max(st - k, 0.0)

    return exp(-r * t) * fsum(prob * pago(x) for x, prob in p.items())


def black_scholes(s0=S0, k=K, t=T, r=R, sigma=SIGMA):
    """Precio analítico para una call europea sin dividendos."""
    def normal(z):
        return 0.5 * (1.0 + erf(z / sqrt(2)))

    d1 = (log(s0 / k) + (r + 0.5 * sigma**2) * t) / (sigma * sqrt(t))
    d2 = d1 - sigma * sqrt(t)
    return s0 * normal(d1) - k * exp(-r * t) * normal(d2)


def mostrar(n=PASOS):
    p = probabilidades(n)
    verificar(p, n)
    print(f"{n} pasos. Distribución de la posición final")
    for x, prob in p.items():
        print(f"{x:>3}   {100 * prob:8.4f} %")
    estimacion = call_discreta(p, n)
    referencia = black_scholes()
    print(f"Valor aproximado    {estimacion:.6f}")
    print(f"Black–Scholes       {referencia:.6f}")
    print(f"Diferencia absoluta {abs(estimacion - referencia):.6f}")
    return p


if __name__ == "__main__":
    mostrar()
