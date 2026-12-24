import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
N=17; V='#5b4b8a'; T='#1d1b22'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.edgecolor':'#8d8794','axes.labelcolor':T,'xtick.color':'#555','ytick.color':'#555'})
def leer(f):
    c=json.load(open(f)); d={}
    for k,v in c.items():
        u=int(k[::-1],2); d[u]=d.get(u,0)+v
    return d
c0=leer('conteos46.json'); c1=leer('conteos46_inicio1.json')
def signo(u): return u-2**N if u>=2**(N-1) else u
def stats(d):
    x=np.array([signo(u) for u in d]); w=np.array(list(d.values())); m=(x*w).sum()/w.sum(); return m
juntas={}
for d in (c0,c1):
    for u,v in d.items(): juntas[u]=juntas.get(u,0)+v
print('medias con signo: inicio0 %.2f inicio1 %.2f juntas %.2f'%(stats(c0),stats(c1),stats(juntas)))
# 1) Lectura del registro tal cual (0 .. 2^17-1): dos montones en los extremos
fig,ax=plt.subplots(1,2,figsize=(10,3.4),sharey=True,gridspec_kw={'wspace':0.06})
for a,lo,hi in [(ax[0],0,70),(ax[1],2**N-70,2**N)]:
    xs=[u for u in juntas if lo<=u<hi]; a.bar(xs,[juntas[u] for u in xs],width=1.6,color=V)
    a.set_xlim(lo-2,hi+2)
ax[0].set_ylabel('cuentas'); ax[0].set_xlabel('valor del registro (inicio)')
ax[1].set_xlabel('valor del registro (final)')
ax[1].spines['left'].set_visible(False); ax[1].tick_params(left=False)
ax[1].set_xticks([2**N-60,2**N-40,2**N-20,2**N-1]); ax[1].set_xticklabels(['2¹⁷−60','2¹⁷−40','2¹⁷−20','2¹⁷−1'])
d=.012; kw=dict(transform=fig.transFigure,color='#8d8794',clip_on=False,lw=1)
plt.savefig('registro80.png',dpi=200,bbox_inches='tight'); plt.close()
# 2) Lectura con signo: inicio |0>, |1> y juntas
fig=plt.figure(figsize=(10,6.2)); g=fig.add_gridspec(2,2,hspace=.5,wspace=.12)
for pos,(d,t) in zip([g[0,0],g[0,1],g[1,:]],[(c0,'empieza en |0⟩: gana el pico izquierdo'),(c1,'empieza en |1⟩: gana el pico derecho'),(juntas,'las dos juntas: dos picos y media ≈ 0')]):
    a=fig.add_subplot(pos); x=[signo(u) for u in d]; a.bar(x,list(d.values()),width=1.6,color=V if d is not juntas else T)
    a.set_title(t,fontsize=11,color=T); a.set_xlim(-84,84); a.set_xticks(range(-80,81,20)); a.set_ylabel('cuentas')
    a.axvline(0,color='#8d8794',lw=.8,ls=':')
a.set_xlabel('posición tras 80 pasos (17 qubits de posición + 1 moneda)')
plt.savefig('cuentas80.png',dpi=200,bbox_inches='tight'); plt.close()

# 3) solo juntas, para la lámina de lectura
fig,a=plt.subplots(figsize=(8,3.6)); x=[signo(u) for u in juntas]; a.bar(x,list(juntas.values()),width=1.6,color=T)
a.set_xlim(-84,84); a.set_xticks(range(-80,81,20)); a.set_ylabel('cuentas'); a.axvline(0,color='#8d8794',lw=.8,ls=':')
a.set_xlabel('posición tras 80 pasos (inicios |0⟩ y |1⟩ juntos)'); plt.savefig('juntas80.png',dpi=200,bbox_inches='tight'); plt.close()
# 4) precios e híbrido
from math import erf, exp, log, sqrt
r,sg,T_,K,S0=0.02,0.2,5.0,100,100
def precio(d):
    x=np.array([signo(u) for u in d],float); p=np.array(list(d.values()),float); p/=p.sum()
    mu=(x*p).sum(); sd=np.sqrt(((x-mu)**2*p).sum()); W=(x-mu)/sd
    ST=S0*np.exp((r-.5*sg**2)*T_+sg*np.sqrt(T_)*W)
    return np.exp(-r*T_)*(p*np.maximum(ST-K,0)).sum(), np.exp(-r*T_)*(p*np.maximum(K-ST,0)).sum(), W, p
Phi=lambda x:.5*(1+erf(x/sqrt(2))); a_=(log(S0/K)+(r+.5*sg**2)*T_)/(sg*sqrt(T_)); b_=a_-sg*sqrt(T_)
bs=(S0*Phi(a_)-K*exp(-r*T_)*Phi(b_), K*exp(-r*T_)*Phi(-b_)-S0*Phi(-a_))
qc,qp,Wq,pq=precio(juntas); hc,hp=0.7*bs[0]+0.3*qc,0.7*bs[1]+0.3*qp
for n,(x,y) in [("Black–Scholes",bs),("Cuántico 80 pasos juntas",(qc,qp)),("Híbrido 0,7/0,3",(hc,hp))]:
    print(f"{n:26s}{x:8.2f}{y:8.2f}  ({100*(x/bs[0]-1):+.1f} %, {100*(y/bs[1]-1):+.1f} %)")
z=np.linspace(-3.3,3.3,400); gz=np.exp(-z**2/2)/np.sqrt(2*np.pi); dz=np.min(np.diff(np.unique(Wq)))
fig,ax=plt.subplots(figsize=(8,4.2))
ax.fill_between(z,0.7*gz,color="#e3ddd2",label="70 % clásico: normal de media 0")
o=np.argsort(Wq); ax.bar(Wq,0.3*pq/dz,width=dz*.7,color=V,label="30 % cuántico: dos picos (80 pasos)")
ax.plot(z,gz,color="#8d8794",lw=1.2,ls="--",label="clásico puro")
ax.set_xlabel("ruido estandarizado W"); ax.set_yticks([]); ax.spines['left'].set_visible(False)
ax.legend(frameon=False,fontsize=9,loc="upper right"); plt.savefig('hibrido80.png',dpi=200,bbox_inches='tight'); plt.close()
