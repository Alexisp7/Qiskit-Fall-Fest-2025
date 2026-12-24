"""Distribución exacta del caminante del cuaderno (10 qubits, 10 pasos, Hadamard en cada paso).

Simula el circuito sin medir (vector de estado), lee las posiciones con el orden de bits
corregido y compara tres casos: la moneda empieza en |0⟩, empieza en |1⟩, y los dos juntos
(mezcla al 50 %). Guarda la figura en img/capturas/inicios.png.

Uso: python hackathon/distribucion_exacta.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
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


def distribucion(moneda_inicial):
    suma, resta = cascada(N, "1").control(1), cascada(N, "0").control(1)
    mapeo = [N] + list(range(N))
    qc = QuantumCircuit(N + 1)
    if moneda_inicial == 1:
        qc.x(N)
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
    return prob


p0, p1 = distribucion(0), distribucion(1)
juntas = {v: 0.5 * p0.get(v, 0) + 0.5 * p1.get(v, 0) for v in set(p0) | set(p1)}
casos = [("inicio |0⟩ → H", p0), ("inicio |1⟩ → H", p1), ("las dos juntas", juntas)]

print(f"{'posición':>9}" + "".join(f"{n:>18}" for n, _ in casos))
for v in sorted(juntas):
    if juntas[v] > 1e-12:
        print(f"{v:+9d}" + "".join(f"{100 * p.get(v, 0):17.2f}%" for _, p in casos))
for n, p in casos:
    print(f"media {n}: {sum(v * q for v, q in p.items()):+.3f}")

fig, ejes = plt.subplots(1, 3, figsize=(13, 3.8), sharey=True)
for ax, (n, p) in zip(ejes, casos):
    xs = [v for v in sorted(p) if p[v] > 1e-12]
    ax.bar(xs, [p[v] for v in xs], width=1.6, color="#5b4b8a")
    ax.set_title(n)
    ax.set_xlabel("posición tras 10 pasos")
ejes[0].set_ylabel("probabilidad exacta")
fig.tight_layout()
salida = Path(__file__).resolve().parent.parent / "img" / "capturas" / "inicios.png"
fig.savefig(salida, dpi=150)
print("figura:", salida.relative_to(salida.parent.parent.parent))
