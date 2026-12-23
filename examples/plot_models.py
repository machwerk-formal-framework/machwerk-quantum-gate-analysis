"""Render a dependency-free SVG of the default illustrative model comparison."""
from pathlib import Path
import math
import sys
import csv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from machwerk_quantum.models import observables

out=Path(__file__).resolve().parent/"model_comparison.svg"
W,H=860,430
left,right,top,bottom=70,800,58,345
x=lambda n:left+(right-left)*n/6
y=lambda v:bottom-(bottom-top)*v
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
       '<title id="title">Constructed repeated phase-channel models</title>',
       '<desc id="desc">The constructed coherent and run-constant sign X error curves coincide; stochastic differs after the first gate. Coherent and run-constant sign can be distinguished by Y.</desc>',
       f'<rect width="{W}" height="{H}" fill="white"/>',
       '<g font-family="system-ui,sans-serif" fill="#19273a">',
       '<text x="70" y="28" font-size="21" font-weight="bold">Same first-gate X error, different repeated-gate models</text>']
for v in [0,.25,.5,.75,1]:
    parts += [f'<path d="M {left} {y(v)} H {right}" stroke="#dbe1e6"/>',
              f'<text x="59" y="{y(v)+4}" text-anchor="end" font-size="12">{v:.0%}</text>']
for n in range(7):
    parts += [f'<text x="{x(n)}" y="{bottom+20}" text-anchor="middle" font-size="13">{n}</text>']
for name,color,dash in [('coherent','#176cc0',''),('run_constant_sign','#ed7b24','7 6'),('stochastic','#19804e','')]:
    vals=[observables(math.pi/3,n,.25)[name]['x_error_probability'] for n in range(7)]
    if name=='run_constant_sign':
        parts.append(f'<polyline points="{" ".join(f"{x(n)},{y(v)}" for n,v in enumerate(vals))}" fill="none" stroke="{color}" stroke-width="2.5" stroke-dasharray="{dash}"/>')
    else:
        parts.append(f'<polyline points="{" ".join(f"{x(n)},{y(v)}" for n,v in enumerate(vals))}" fill="none" stroke="{color}" stroke-width="3.2"/>')
        for n,v in enumerate(vals):
            parts.append(f'<circle cx="{x(n)}" cy="{y(v)}" r="3.5" fill="{color}"/>')
parts+=[f'<path d="M {left} {top} V {bottom} H {right}" fill="none" stroke="#1b2939"/>',
        '<text x="432" y="391" text-anchor="middle" font-size="14">Repeated gates n</text>',
        '<text transform="translate(20 205) rotate(-90)" text-anchor="middle" font-size="13">X-error probability</text>',
        '<text x="82" y="414" font-size="12" fill="#176cc0">Blue: coherent</text>',
        '<text x="235" y="414" font-size="12" fill="#ed7b24">Orange dashed: run-constant sign (same X)</text>',
        '<text x="555" y="414" font-size="12" fill="#19804e">Green: independent stochastic</text>',
        '</g></svg>']
out.write_text('\n'.join(parts)+'\n',encoding='utf-8')
print(out.name)
