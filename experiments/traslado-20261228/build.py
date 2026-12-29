from pathlib import Path
import base64, io, math, random
import numpy as np
from PIL import Image, ImageDraw
ROOT=Path(__file__).parent
W,H=900,660
rng=np.random.default_rng(66731); r=random.Random(66731)
y,x=np.mgrid[0:H,0:W]; grain=rng.normal(0,1.7,(H,W)); light=1.8*np.sin(x/171+y/263)+.9*np.cos(y/35)
base=np.clip(np.array([237,231,216])[None,None,:]+(grain+light)[:,:,None],0,255).astype('uint8')
im=Image.fromarray(base); d=ImageDraw.Draw(im,'RGBA')
# Fields of individually drawn, non-periodic ink strokes. The source is an authored print,
# not a diagram of the moving rectangle.
for k in range(245):
    u=k/244; x0=96+u*453+9*math.sin(u*13)+r.uniform(-2,2)
    y0=125+95*math.sin(u*2.45)+16*math.sin(u*17)+r.uniform(-6,6)
    y1=566-76*math.sin(u*3.4)+11*math.sin(u*29)+r.uniform(-10,10)
    pts=[]
    for j in range(63):
        t=j/62; yy=y0+(y1-y0)*t
        xx=x0+42*math.sin(t*2.9+u*1.8)-38*math.sin(u*1.8)+9*math.sin(t*14+u*6)+r.uniform(-.55,.55)
        pts.append((xx,yy))
    d.line(pts,fill=(36,47,49,r.randrange(65,155)),width=r.choice([1,1,1,2]))
# A second group of long diagonal impressions, interrupted as if incompletely inked.
for k in range(172):
    u=k/171; x0=352+u*419; y0=105+28*math.sin(u*9)+r.uniform(-5,5)
    span=158+102*math.sin(u*2.2)+r.uniform(-20,12)
    pts=[]
    for j in range(40):
        t=j/39; xx=x0-150*t+27*math.sin(t*2.5+u*3)-27*math.sin(u*3)
        yy=y0+span*t+14*math.sin(t*5+u*5)
        if 0<xx<W and 0<yy<H: pts.append((xx,yy))
    if len(pts)>2: d.line(pts,fill=(22,62,79,r.randrange(55,150)),width=r.choice([1,1,2]))
# Compact vermilion impressions intentionally within the starting parcel; not a border.
for k in range(48):
    u=k/47; yy=253+u*83+r.uniform(-1.8,1.8)
    left=231+8*math.sin(u*8)+r.uniform(-2,2); right=319-14*math.sin(u*5)+r.uniform(-2,3)
    pts=[(left+(right-left)*j/28, yy+2.6*math.sin(j/28*5+u*9)+r.uniform(-.7,.7)) for j in range(29)]
    d.line(pts,fill=(149,51,35,r.randrange(120,220)),width=r.choice([1,2,2]))
# Scattered small contact marks, avoiding a perfectly machined surface.
for k in range(1300):
    xx=r.randrange(100,780); yy=r.randrange(100,575)
    if r.random()<.55 and not (160<xx<360 and 220<yy<370): continue
    d.point((xx,yy),fill=(55,49,42,r.randrange(8,60)))
buf=io.BytesIO(); im.save(buf,format='PNG',optimize=True)
html=(ROOT/'template.html').read_text().replace('@@PNG@@',base64.b64encode(buf.getvalue()).decode())
(ROOT/'index.html').write_text(html)
