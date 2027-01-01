from pathlib import Path
import math, random

# A fixed drawing. All geometry is authored here, not sampled from images.
W,H=960,1240
rng=random.Random(3189)
paths=[]
# Coordinates on the sheet before the two sides are independently displaced.
# The common cut is slightly bowed and oblique, not a painted line.
def cut(x):
    return 652-0.42*(x-480)+23*math.sin((x-160)/125)

def place(x,y,side):
    t=(y-130)/980
    u=(x-480)/350
    # Broad folds in the continuous ruled sheet: line spacing changes as a group.
    fold=51*math.sin(2.6*u+1.8*t)*math.sin(math.pi*t)**2
    fold+=18*math.sin(5.2*u-2.8*t)*math.sin(math.pi*t)**3
    d=y-cut(x)
    # Offset is greatest near the cut and vanishes towards the outer margins.
    influence=math.exp(-abs(d)/180)
    skew=(18+15*math.sin(2.5*u))*influence
    separation=(4+15*math.exp(-((u+.12)/.58)**2))*influence
    return x+fold+(skew if side==1 else -skew*.35), y+(separation if side==1 else -separation*.4)

for i in range(126):
    x=155+i*5.2+rng.uniform(-.19,.19)
    start=137+9*math.sin(i*.061)+rng.uniform(-2,2)
    end=1096+11*math.sin(i*.049+1.9)+rng.uniform(-2,2)
    for side,lo,hi in [(0,start,cut(x)),(1,cut(x),end)]:
        n=max(2,math.ceil((hi-lo)/3))
        pts=[place(x,lo+(hi-lo)*j/n,side) for j in range(n+1)]
        d='M'+'L'.join(f'{a:.2f},{b:.2f}' for a,b in pts)
        width=rng.uniform(.66,1.13)
        opacity=rng.uniform(.76,.94)
        paths.append(f'<path d="{d}" stroke="#283632" stroke-width="{width:.2f}" opacity="{opacity:.3f}"/>')
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="A field of fine dark green ruled lines, gently folded and separated along an oblique opening on warm white paper."><rect width="100%" height="100%" fill="#f1ede2"/><g fill="none" stroke-linecap="round" stroke-linejoin="round">{''.join(paths)}</g></svg>'''
html=f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dos márgenes</title><style>html{{background:#242724;color:#e7e4db}}body{{margin:0;min-height:100svh;display:grid;place-items:center}}main{{width:min(94vw,calc(91svh * 960 / 1240));padding:2vh 0}}svg{{display:block;width:100%;height:auto}}h1{{font:normal 13px Georgia,serif;margin:11px 0 0;letter-spacing:.03em}}@media print{{html{{background:white;color:black}}main{{width:100%;padding:0}}h1{{display:none}}}}</style><main>{svg}<h1>Dos márgenes</h1></main></html>'''
p=Path(__file__).resolve().parent
(p/'drawing.svg').write_text(svg,encoding='utf8')
(p/'preview.html').write_text(html,encoding='utf8')
