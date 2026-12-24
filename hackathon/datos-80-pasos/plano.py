# Mismo circuito de la celda «MODELO DE CAMINANTE CUANTICO», con cada compuerta controlada escrita como
# un solo MCX (moneda + controles) para que Aer no tenga que sintetizar 160 compuertas de 18 controles.
import time, json, sys
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import XGate
from qiskit_aer import AerSimulator
from qiskit.quantum_info import Statevector

def original(N, steps):
    def cascada_gate(N):
        qc = QuantumCircuit(N)
        for target in range(N-1):
            controles = list(range(target+1, N))
            qc.append(XGate().control(len(controles)), controles + [target])
        qc.x(N-1); return qc.to_gate()
    def cascada_inversa_gate(N):
        qc = QuantumCircuit(N)
        for target in range(N - 1):
            controles = list(range(target + 1, N))
            qc.append(XGate().control(len(controles), ctrl_state='0'*len(controles)), controles + [target])
        qc.x(N-1); return qc.to_gate()
    pos=cascada_gate(N).control(1, ctrl_state='1'); neg=cascada_inversa_gate(N).control(1, ctrl_state='0')
    m=[N]+list(range(N)); qc=QuantumCircuit(N+1)
    for _ in range(steps):
        qc.x(N); qc.h(N); qc.append(pos,m); qc.append(neg,m)
    return qc

def plano(N, steps):
    qc=QuantumCircuit(N+1)
    for _ in range(steps):
        qc.x(N); qc.h(N)
        # +1 si moneda = 1
        for target in range(N-1):
            c=list(range(target+1,N)); qc.append(XGate().control(len(c)+1, ctrl_state='1'*len(c)+'1'), [N]+c+[target])
        qc.cx(N, N-1)
        # -1 si moneda = 0
        for target in range(N-1):
            c=list(range(target+1,N)); qc.append(XGate().control(len(c)+1, ctrl_state='0'*len(c)+'0'), [N]+c+[target])
        qc.cx(N, N-1, ctrl_state='0')
    return qc

if sys.argv[1]=='verificar':
    for N,s in [(3,7),(4,6),(5,9)]:
        a=Statevector(original(N,s)); b=Statevector(plano(N,s))
        print(N,s,'iguales:', abs(a.inner(b))>1-1e-9)
else:
    N,steps,shots=17,80,2000; t0=time.time()
    qc=plano(N,steps); qc.measure_all()
    sim=AerSimulator(); tq=transpile(qc,sim); print('transpile',round(time.time()-t0,1))
    c=sim.run(tq,shots=shots,seed_simulator=2025).result().get_counts()
    c={k[-N:]:0 for k in c} | {}
    raw=sim.run(tq,shots=shots,seed_simulator=2025).result().get_counts()
    out={}
    for k,v in raw.items(): out[k[-N:]]=out.get(k[-N:],0)+v
    json.dump(out,open('/tmp/n17/conteos46.json','w')); print('run',round(time.time()-t0,1),len(out))
