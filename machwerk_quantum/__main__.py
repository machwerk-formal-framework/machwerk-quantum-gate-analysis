"""Standard-library command-line entry point."""
import argparse
import csv
import json
import math
import sys
from .models import observables
from .contrast import affine_contrast, published_reference
from .diagnostics import phase_fiber, trd_graph


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    s = subs.add_parser("compare", help="compare three declared repeated-gate models")
    s.add_argument("--theta", type=float, default=math.pi/3, help="rotation in radians")
    s.add_argument("--p", type=float, default=None, help="stochastic Z probability; defaults to matched single-pass error")
    s.add_argument("--max-n", type=int, default=6)
    s.add_argument("--format", choices=["json","csv"],default="json")
    p = subs.add_parser("fiber", help="exact Re(g), Re(g^2) phase-channel fiber")
    p.add_argument("a"); p.add_argument("b"); p.add_argument("--y")
    t = subs.add_parser("trd", help="positive comparison graph compatibility")
    t.add_argument("edges",nargs="+",help="i,j,positive_ratio")
    c = subs.add_parser("contrast", help="three equally spaced error estimates")
    c.add_argument("--values",nargs=3,required=True)
    c.add_argument("--errors",nargs=3)
    subs.add_parser("reference", help="reproduce published IQM estimates")
    args = parser.parse_args()
    try:
        if args.command=="compare":
            if not 0<=args.max_n<=100000:
                raise ValueError("max-n must lie in [0,100000]")
            out=[{"n":n,"model":name,**obs}
                 for n in range(args.max_n+1)
                 for name,obs in observables(args.theta,n,args.p).items()]
            if args.format=="csv":
                writer=csv.DictWriter(sys.stdout,fieldnames=["n","model","x","y","x_error_probability"])
                writer.writeheader(); writer.writerows(out); return
        elif args.command=="fiber":
            out=phase_fiber(args.a,args.b,args.y)
        elif args.command=="trd":
            out=trd_graph([s.split(",") for s in args.edges])
        elif args.command=="contrast":
            out=affine_contrast(args.values,args.errors)
        else:
            out=published_reference()
    except (ValueError,TypeError,ZeroDivisionError) as err:
        parser.error(str(err))
    print(json.dumps(out,indent=2,allow_nan=False))

if __name__=="__main__":
    main()
