"""Distribución exacta del caminante del cuaderno (10 qubits, 10 pasos, moneda Hadamard).

Simula el circuito sin medir (vector de estado) y lee las posiciones con el orden
de bits corregido. Uso: python distribucion_exacta.py
"""
from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate
from qiskit.quantum_info import Statevector

N, PASOS = 10, 10


def cascada(N, ctrl_state):
    qc = QuantumCircuit(N)
    for target in range(N - 1):
        controles = list(range(target + 1, N))
        qc.append(XGate().control(len(controles), ctrl_state=ctrl_state * len(controles)), controles + [target])
    qc.x(N - 1)
    return qc.to_gate()


suma, resta = cascada(N, "1").control(1), cascada(N, "0").control(1)
mapeo = [N] + list(range(N))
qc = QuantumCircuit(N + 1)
for _ in range(PASOS):
    qc.h(N)
    qc.append(suma, mapeo)
    qc.x(N)
    qc.append(resta, mapeo)
    qc.x(N)

prob = {}
for b, p in Statevector(qc).probabilities_dict().items():
    v = int(b[-N:][::-1], 2)
    v = v - 2**N if v >= 2**(N - 1) else v
    prob[v] = prob.get(v, 0) + p

for v in sorted(prob):
    if prob[v] > 1e-12:
        print(f"posición {v:+3d}: {100 * prob[v]:6.2f} %")
