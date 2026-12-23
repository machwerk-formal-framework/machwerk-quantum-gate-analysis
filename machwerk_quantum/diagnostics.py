"""Reference calculator for the specified phase-channel family and exact TRD graph.
No empirical fit, no automatic noise identification, no claim of general tomography.
Examples: python3 pruefkalkuel.py phase -- 1/2 -1/2
          python3 pruefkalkuel.py phase 1/2 1/4 --y 0
          python3 pruefkalkuel.py trd 0,1,5/4 1,2,5/4 0,2,25/16
"""
import argparse
from fractions import Fraction as F
import math
from collections import defaultdict, deque

def phase_fiber(a, b, y=None):
    """Exact constraints; an irrational imaginary magnitude is represented by its square."""
    a,b=F(a),F(b)
    if abs(a)>1 or not 2*a*a-1<=b<=a*a:
        return {"status":"incompatible with phase-channel model","candidates":[]}
    square=a*a-b
    if y is not None:
        y=F(y)
        if y*y!=square:
            return {"status":"incompatible with phase-channel model","candidates":[]}
        return {"status":"unique","real":str(a),"imaginary":str(y),
                "phase_defined":a!=0 or y!=0}
    if square==0:
        return {"status":"unique","real":str(a),"imaginary":"0","phase_defined":a!=0}
    return {"status":"two candidates","real":str(a),"imaginary":"+/- sqrt("+str(square)+")",
            "phase_defined":True}

def trd_graph(edges):
    """Exact positive ratio consistency. Edges are (i,j,Xij).
    Checks compatibility, not the presence of a completed TRD in every edge.
    Input provenance and independence must be established separately."""
    edges=list(edges)
    adj=defaultdict(list)
    seen=set()
    for i,j,x in edges:
        x=F(x)
        if x<=0 or i==j:
            raise ValueError("This positive quotient model requires x>0 and distinct vertices.")
        key=frozenset((i,j))
        if key in seen:
            raise ValueError("Duplicate/reverse edge is not a distinct simple-graph comparison.")
        seen.add(key)
        adj[i].append((j,x));adj[j].append((i,1/x))
    R={}
    roots=[]
    for root in adj:
        if root in R:continue
        roots.append(root);R[root]=F(1);Q=deque([root])
        while Q:
            i=Q.popleft()
            for j,x in adj[i]:
                if j not in R:
                    R[j]=R[i]/x;Q.append(j)
    out=[]
    for i,j,x in edges:
        x=F(x);ratio=(R[i]/R[j])/x
        out.append({"edge":[i,j],"closure_ratio":str(ratio),"log_residual":(math.log1p(float(ratio-1)) if F(1,2)<=ratio<=2 else
                         math.log(ratio.numerator)-math.log(ratio.denominator))})
    return {"exactly_consistent":all(e["closure_ratio"]=="1" for e in out),
            "components":len(roots),"cycle_rank":len(edges)-len(R)+len(roots),"representatives":{k:str(v) for k,v in R.items()},
            "residuals":out}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest="cmd",required=True)
    ph=subs.add_parser("phase");ph.add_argument("x1");ph.add_argument("x2");ph.add_argument("--y")
    tr=subs.add_parser("trd");tr.add_argument("edges",nargs="+",help="i,j,positive_ratio")
    args=parser.parse_args()
    import json
    value=phase_fiber(args.x1,args.x2,args.y) if args.cmd=="phase" else trd_graph([s.split(",") for s in args.edges])
    print(json.dumps(value,indent=2))
if __name__=="__main__":main()
