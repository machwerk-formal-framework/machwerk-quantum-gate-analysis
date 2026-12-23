from fractions import Fraction as F
import math, cmath, itertools, csv
from pathlib import Path
with (Path(__file__).resolve().parents[1] / "data" / "marxer_2026_reference_estimates.csv").open(newline="") as stream:
    refs={row["quantity"]:row for row in csv.DictReader(stream)}
def val(key): return F(refs[key]["value"])
def unc(key): return F(refs[key]["uncertainty"])
# Exact constructed model table.
cosn=(1,F(1,2),F(-1,2),-1,F(-1,2),F(1,2),1)
qC=[F(1-c,2) for c in cosn]
qS=[(1-F(1,2)**n)/2 for n in range(7)]
assert qC==[0,F(1,4),F(3,4),1,F(3,4),F(1,4),0]
assert qS==[0,F(1,4),F(3,8),F(7,16),F(15,32),F(31,64),F(63,128)]
assert max(range(1,7),key=lambda n:abs(qC[n]-qS[n]))==3
assert F(2+cosn[1],3)==1-F(2,3)*F(1,4)==F(5,6)
assert (1+2*F(1,2)**2)/3==F(1,2)
print("PASS: seven channel sequences, equal fidelity, distinct unitarity.")
# Reconstruction exhaustive on a rational grid. For each tested a,b,
# nonempty iff interval condition; construct imaginary square root and check.
for a in [F(i,10) for i in range(-10,11)]:
    for b in [F(j,100) for j in range(-100,101)]:
        valid=abs(a)<=1 and 2*a*a-1<=b<=a*a
        assert valid==(a*a-b>=0 and 2*a*a-b<=1)
        if valid:
            g=complex(float(a),math.sqrt(float(a*a-b)))
            assert abs(g)<=1+1e-14 and abs((g*g).real-float(b))<1e-14
            assert (b==a*a)==(g==g.conjugate())
print("PASS: 4,221 exact feasibility checks and numerical reconstruction.")
# Structured positive ratio tests
A0,A1,A2=1,F(4,5),F(16,25)
assert A0/A1*A1/A2==A0/A2 and A0/A1==A1/A2
A2=F(12,25)
assert A0/A1*A1/A2==A0/A2 and A0/A1!=A1/A2
assert F(125,64)/2==F(125,128)
assert abs(math.log(125/128)-(-.023716526617316044))<1e-14
print("PASS: TRD stationary/nonstationary comparisons, global cycle discrepancy.")
# Published 2025 preprint Fig 3(a), values from published legend; in 10^-4 units.
keys=[f"CZ_block_error_n{n}" for n in (1,3,5)]
r=[10000*val(k) for k in keys]; u=[10000*unc(k) for k in keys]
K=r[2]-2*r[1]+r[0]
rad=u[2]+2*u[1]+u[0]
assert K==F(57,10) and (K-rad,K+rad)==(2,F(94,10))
assert (r[2]-r[1])/(r[1]-r[0])==F(200,143)
assert K/8==F(57,80)
print("PASS: IQM finite difference =",float(K),"×10^-4, interval",float(K-rad),float(K+rad))
# Eq S53 in units of microseconds.
tau=val("tau")
terms=[F(3,10)*tau/val("Q1_T1"),F(3,8)*tau/val("Q1_Tphi1"),F(3,8)*(tau/val("Q1_Tphi2"))**2,
       F(1,2)*tau/val("Q2_T1"),F(31,40)*tau/val("Q2_Tphi1"),F(31,40)*(tau/val("Q2_Tphi2"))**2]
tot=sum(terms)
print("PASS: S53 sum =",float(tot),"residual with leakage",float(val("CZ_mean_40h")-tot-val("total_leakage")))
assert abs(float(tot)-.0006140974522855556)<1e-16
theta=float(val("PALEA_angle"))
L=math.sin(theta/2)**2
sigL=.5*math.sin(theta)*float(unc("PALEA_angle"))
assert abs(L-.0362261515751566)<1e-14
phi=float(val("SWAP_angle"))
r=(16-(2+2*math.cos(phi/2))**2)/20
sigR=(2+2*math.cos(phi/2))*math.sin(phi/2)/10*float(unc("SWAP_angle"))
assert abs(r-3.920319951227214e-5)<1e-15
print("PASS: PALEA transition",L,sigL,"SWAP infidelity",r,sigR)
# Four distinct Schwarzgrenzen and m2 test.
U={1,-1,1j,-1j,0,.5,-.5}
def fixpoint(observe,ops):
    A={g for g in U if sum(observe(h)==observe(g) for h in U)==1}
    S=A
    while True:
        S1={g for g in A if all(op(g) in S for op in ops)}
        if S1==S:return S
        S=S1
assert fixpoint(lambda g:g.real,[lambda g:g*g])=={1,-1}
assert fixpoint(lambda g:g.real,[lambda g:g*g,lambda g:1j*g])==set()
assert fixpoint(lambda g:(g.real,g.imag),[lambda g:g*g,lambda g:1j*g])=={1,-1,1j,-1j,0}
print("PASS: three m2 fixed points checked independently.")
d=[3/8,9/16,math.sqrt(3)/4,63/128]
N=[math.ceil(2*math.log(100)/x**2) for x in d]
assert N==[66,30,50,39]
assert [math.exp(-n*x*x/2)<=.01 for n,x in zip(N,d)]==[True]*4
assert [3*N[0],4*N[1],2*N[2],7*N[3]]==[198,120,100,273]
print("PASS: experiment design, Hoeffding bounds and costs.")
theta=math.pi/3
for n in range(1,7):
    gm=(cmath.exp(1j*n*theta)+cmath.exp(-1j*n*theta))/2
    gs=sum(cmath.exp(1j*theta*sum(signs)) for signs in itertools.product([-1,1],repeat=n))/(2**n)
    assert abs(gm.real-math.cos(n*theta))<1e-14 and abs(gm.imag)<1e-14
    assert abs(gs-math.cos(theta)**n)<1e-14
assert abs((1-gm.real)/2)<1e-14
for n in range(1,12):
    var=F(1,4)
    assert n*var+2*sum((n-k)*var for k in range(1,n))==n*n*var
print("PASS: independent and run-constant signs, quadratic correlation sum.")
