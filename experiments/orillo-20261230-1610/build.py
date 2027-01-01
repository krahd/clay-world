"""Original deterministic digital drawing. Python 3 / Pillow 12.3."""
from pathlib import Path
import random, math, base64
from PIL import Image, ImageDraw
P=Path(__file__).resolve().parent
rng=random.Random(62031)
W,H=1500,2000
im=Image.new('RGB',(W,H),'#eae3d4'); d=ImageDraw.Draw(im)
cols,rows=112,156
x0,y0,dx,dy=260,166,8.8,8.5
# Every warp has its own dye, and remains continuous below the last crossing.
ends=[]; warp=[]; xs=[]; widths=[]
for i in range(cols):
    # cut edge: no symmetric central motif, irregular steps and a deep narrow opening
    end=128+16*math.sin(i*.047+1.5)+9*math.sin(i*.102+2.2)
    end-=54*math.exp(-((i-78)/13.5)**2)
    end+=rng.randrange(-2,3)
    ends.append(max(52,min(rows-1,round(end))))
    # indigo warp band, interrupted by narrow undyed ribs
    if i in (9,10,11,44,45,46,47,100,101): base=(177,169,143)
    elif 53<=i<=59: base=(117,111,97)
    else: base=(48,65,73) if i<66 else (40,55,65)
    q=rng.randint(-11,11); warp.append(tuple(max(0,min(255,v+q)) for v in base))
    xs.append(x0+i*dx+rng.uniform(-.55,.55)); widths.append(rng.choice([3,4,4,5]))
# slightly irregular horizontal picks; long vertical threads remain a part of the drawing.
ys=[y0+j*dy+0.6*math.sin(j*.6)+rng.uniform(-.28,.28) for j in range(rows)]
for i in range(cols):
    x=xs[i]; y=ys[ends[i]]; top=y0-rng.uniform(17,39)
    trail=min(H-124,y+rng.uniform(135,360)+300*math.exp(-((i-77)/20)**2))
    drift=rng.uniform(-35,35)+25*math.sin(i*.075)
    phase=rng.uniform(0,6.28)
    pts=[(x+0.6*math.sin((yy-y0)*.034+i*.37),yy) for yy in range(int(top),int(y)+1,4)]
    pts+= [(x+drift*(t**1.8)+ (2+8*t)*math.sin(t*5+phase)*t, y+(trail-y)*t) for t in [k/90 for k in range(91)]]
    d.line(pts,fill=warp[i],width=widths[i],joint='curve')
# A discontinuous weft, laid in contiguous runs. At each crossing one yarn is foreground.
for j,y in enumerate(ys):
    active=[i for i in range(cols) if j<=ends[i]]
    if not active: continue
    runs=[]
    for i in active:
        if not runs or i!=runs[-1][-1]+1:runs.append([i])
        else:runs[-1].append(i)
    # sparse red-brown bands, interrupted as the woven section splits
    if 32<=j<=35 or 104<=j<=109: base=(142,75,54)
    elif 61<=j<=63: base=(181,154,112)
    else: base=(102,113,115) if j%7<3 else (82,94,99)
    v=rng.randint(-9,9); c=tuple(k+v for k in base)
    for run in runs:
        a,b=run[0],run[-1]
        points=[(xs[i],y+.65*math.sin(i*.28+j*.19)) for i in run]
        if len(points)==1: points=[(xs[a]-2,y),(xs[a]+2,y)]
        else: points=[(points[0][0]-3,points[0][1])]+points+[(points[-1][0]+3,points[-1][1])]
        d.line(points,fill=c,width=4,joint='curve')
        # Two-over/two-under twill, changed direction at a wandering join.
        for i in run:
            join=37+round(12*math.sin(j*.029+0.8))
            k=(i+j if i<join else 2*join-i+j)%4
            if k>=2: continue
            xx=xs[i]+0.6*math.sin((y-y0)*.034+i*.37)
            d.line([(xx-.1,y-3.4),(xx+.1,y+3.5)],fill=warp[i],width=widths[i])
# A very fine drawing, not a claim to simulate cloth mechanics.
im.save(P/'orillo.png',compress_level=9)
b64=base64.b64encode((P/'orillo.png').read_bytes()).decode()
html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Orillo</title><style>
*{box-sizing:border-box}html{background:#eae3d4;color:#373b3b}body{margin:0}main{min-height:100svh;display:grid;place-items:center;padding:20px}figure{margin:0;max-width:100%;display:flex;flex-direction:column;align-items:center}img{display:block;max-width:100%;width:auto;height:auto;max-height:calc(100svh - 80px);object-fit:contain}figcaption{font:12px/1.5 Georgia,serif;letter-spacing:.13em;margin:8px 0}a{color:inherit;text-underline-offset:3px}@media print{@page{size:A3 portrait;margin:0}main{padding:0;min-height:0}img{width:100%;height:auto;max-height:none}figcaption{display:none}}@media(max-width:480px){main{padding:4px}img{max-height:calc(100svh - 56px)}}
</style><main><figure><img alt="Dibujo vertical de una urdimbre azul grisácea, con bandas rojizas. La trama termina a distintas alturas; los hilos sueltos se prolongan sobre el fondo claro." src="data:image/png;base64,'''+b64+'''"><figcaption>Orillo</figcaption></figure></main></html>'''
(P/'index.html').write_text(html,encoding='utf-8')
