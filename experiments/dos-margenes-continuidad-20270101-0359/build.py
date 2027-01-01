from pathlib import Path
import math, random

# All curves are continuous, with unchanged order across each horizontal slice.
# A local, asymmetrical dilation creates a space from the line field itself.
W,H=960,1240
rng=random.Random(3189)
paths=[]
for i in range(126):
    x0=155+i*5.2+rng.uniform(-.19,.19)
    start=137+9*math.sin(i*.061)+rng.uniform(-2,2)
    end=1096+11*math.sin(i*.049+1.9)+rng.uniform(-2,2)
    pts=[]
    n=math.ceil((end-start)/2)
    for j in range(n+1):
        y=start+(end-start)*j/n
        t=(y-130)/980
        u=(x0-480)/350
        fold=36*math.sin(2.6*u+1.8*t)*math.sin(math.pi*t)**2
        # The dilation increases, then closes. The dividing location migrates
        # through the original ruled field, crossing individual line identities.
        centre=480+78*math.sin((y-550)/185)+.10*(y-620)
        env=math.exp(-((y-620)/177)**4)
        strength=65*env*(.83+.17*math.sin(y/79))
        # Taper displacement near lateral boundaries, conserving the sheet width.
        delta=strength*math.tanh((x0-centre)/9)*max(0,1-u*u)**1.25
        x=x0+fold+delta
        pts.append((x,y))
    d='M'+'L'.join(f'{a:.2f},{b:.2f}' for a,b in pts)
    paths.append(f'<path d="{d}" stroke="#283632" stroke-width="{rng.uniform(.66,1.13):.2f}" opacity="{rng.uniform(.76,.94):.3f}"/>')
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Continuous fine dark green lines spread and reconverge across a warm white sheet."><rect width="100%" height="100%" fill="#f1ede2"/><g fill="none" stroke-linecap="round" stroke-linejoin="round">{''.join(paths)}</g></svg>'''
html=f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dos márgenes — Continuidad</title><style>html{{background:#242724;color:#e7e4db}}body{{margin:0;min-height:100svh;display:grid;place-items:center}}main{{width:min(94vw,calc(91svh * 960 / 1240));padding:2vh 0}}svg{{display:block;width:100%;height:auto}}h1{{font:normal 13px Georgia,serif;margin:11px 0 0;letter-spacing:.03em}}@media print{{html{{background:white;color:black}}main{{width:100%;padding:0}}h1{{display:none}}}}</style><main>{svg}<h1>Dos márgenes — Continuidad</h1></main></html>'''
p=Path(__file__).resolve().parent
(p/'drawing.svg').write_text(svg,encoding='utf8')
(p/'preview.html').write_text(html,encoding='utf8')
