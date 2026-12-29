from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
import base64
P=Path(__file__).resolve().parent
W,H=1600,1100
rng=np.random.default_rng(128129)
y,x=np.mgrid[0:H,0:W].astype('float32'); X=x/W; Y=y/H
# Atmospheric underpainting. The horizon is set deliberately low in the sky.
def noise(w,h):
    a=rng.integers(0,256,(h,w),dtype=np.uint8)
    return np.asarray(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC),dtype=np.float32)/255-.5
n= noise(12,9)*.62+noise(51,32)*.25+noise(190,125)*.13
horizon=.445+.008*np.sin(X*18)+.005*np.cos(X*49)
# Warm horizon under a deep ultramarine sky; cool foreground.
sky=np.clip(Y/.46,0,1); sky=sky**2.8
col=np.zeros((H,W,3),dtype='float32')
for j,(a,b) in enumerate(zip((20,29,56),(94,70,80))): col[:,:,j]=a+(b-a)*sky+n*(18 if j==2 else 15)
# Stained clouds, elongated and discontinuous.
cloud=np.exp(-((Y-(.30+.03*np.sin(X*9)))/.052)**2)*np.maximum(noise(17,7)+.09,0)
col+=cloud[:,:,None]*np.array([13,6,4])
# Light over a field, weighted toward the right. It runs out of the picture.
ground=Y>horizon
pool=np.exp(-(((X-.76)/.35)**2+((Y-.68)/.25)**2)*1.3)
fall=np.clip((Y-horizon)/.55,0,1)
for j,(base,illum) in enumerate(zip((25,39,42),(109,106,51))):
    field=base+pool*illum+fall*(-8 if j<2 else 3)+n*26
    col[:,:,j]=np.where(ground,field,col[:,:,j])
# Diffuse glow of the lamp, upper right, bleeding into the sky.
glow=np.exp(-(((X-.824)/.075)**2+((Y-.186)/.073)**2)*1.65)
col+=glow[:,:,None]*np.array([74,62,35])
col+=rng.normal(0,1.1,(H,W,1))
im=Image.fromarray(np.uint8(np.clip(col,0,255)),'RGB'); d=ImageDraw.Draw(im,'RGBA')
# distant, irregular dark stand of trees and roofs. no photographic source.
# Layered silhouettes, with clusters of foliage rather than a jagged polygon.
for band in range(2):
    for i in range(-35,W+45,7):
        z=481+11*np.sin(i*.011)+7*np.sin(i*.038)-23*np.exp(-((i-180)/95)**2)
        z+=rng.normal(0,2)+(band-1)*11
        r=rng.uniform(8,24); height=rng.uniform(10,25)
        shade=(25,37,44,165) if band==0 else (19,32,36,225)
        d.ellipse((i-r,z-height,i+r,z+height*.55),fill=shade)
        d.rectangle((i-r*.7,z,i+r*.7,521),fill=shade)
# A single low wall, interrupted by seams and changes in weathered paint.
for a,b,c in [(0,280,(49,55,60)),(280,590,(46,53,55)),(590,1053,(61,62,58)),(1053,1600,(96,88,58))]:
    top=lambda xx: 514-xx*.0075
    d.polygon([(a,top(a)),(b,top(b)),(b,top(b)+15),(a,top(a)+15)],fill=(*c,210))
    d.line([(a,top(a)),(b,top(b))],fill=(148,133,100,85),width=2)
    for xx in range(a,b,16):
        zz=top(xx)+rng.uniform(4,13);d.line((xx,zz,xx+rng.uniform(7,16),zz-.1),fill=(25,35,41,75),width=1)
    d.line((a,top(a),a,top(a)+15),fill=(27,35,40,190),width=2)
# Dry-brush foreground. Brush length grows with depth; density follows perspective.
for _ in range(47000):
    xx=float(rng.uniform(0,W)); yy=float(rng.uniform(525,H)); depth=(yy-500)/600
    if rng.random()>.30+.70*depth: continue
    pp=float(np.exp(-((((xx/W)-.76)/.35)**2+(((yy/H)-.68)/.25)**2)*1.3))
    base=np.array([33,52,53])+pp*np.array([103,100,34])+rng.normal(0,19,3)
    if rng.random()<.14: base+=np.array([18,5,-9])
    rgba=tuple(np.uint8(np.clip(base,0,255)))+(int(rng.integers(24,109)),)
    l=float(rng.uniform(1,7)+depth*rng.uniform(2,25)); rise=rng.uniform(-1.2,1.2)*depth
    d.line((xx,yy,xx+l,yy+rise),fill=rgba,width=max(1,int(1+depth*rng.uniform(0,2.7))))
# A partially erased touchline cuts the lit field, its near end leaves the picture.
# Draw through separate imperfect strokes, not a vector polygon.
for i in range(2300):
    t=rng.uniform(.0,1.18); xx=1150-900*t; yy=528+620*t
    xx+=rng.normal(0,1+5*t); yy+=rng.normal(0,1.5+3*t)
    if yy>=H or rng.random()<(.13+.12*np.sin(t*90)):continue
    pp=np.exp(-((((xx/W)-.76)/.35)**2+(((yy/H)-.68)/.25)**2)*1.3)
    b=np.array([100,113,106])+pp*np.array([63,46,13])+rng.normal(0,10)
    d.line((xx,yy,xx-rng.uniform(2,7)*(.3+t),yy+rng.uniform(2,5)*(.3+t)),fill=tuple(np.uint8(np.clip(b,0,255)))+(int(rng.integers(50,155)),),width=int(1+3*t))
# Opposite line, farther in depth, interrupted by worn turf.
for i in range(800):
    t=rng.uniform(0,1); xx=1150+535*t; yy=528+54*t
    if rng.random()<.2:continue
    d.line((xx,yy+rng.normal(0,1.5),xx+3,yy+.3),fill=(173,161,111,90),width=2)
# One distant goal, slightly off-axis, with sparse slack netting.
A=(851,517);B=(961,515);C=(961,468);D=(851,473)
for k in range(1,10):
    t=k/10; xx=851+110*t
    d.line((xx,473-5*t,xx+10,513),fill=(121,128,113,53),width=1)
for k in range(1,6):
    t=k/6; d.line((851+4*t,473+44*t,961+10*t,468+47*t),fill=(132,135,116,50),width=1)
d.line([A,D,C,B],fill=(175,171,139,180),width=3)
d.line((961,468,974,479,971,514),fill=(87,95,88,150),width=2)
# Unlit counterpart, just legible against the sky.
d.line((196,514,204,269),fill=(15,25,39,210),width=5)
d.line((185,267,226,269),fill=(15,23,37,215),width=7)
for i in range(4):
    a=187+i*10;d.rectangle((a,265,a+7,269),fill=(32,39,51,220))
# Floodlight support, faint warm edge and distinct lamps. Light itself is tiny.
d.line((1315,504,1319,212),fill=(25,35,48,255),width=7)
d.line((1319,504,1322,212),fill=(141,120,89,100),width=2)
d.line((1294,211,1341,208),fill=(31,33,46,255),width=8)
for i in range(4):
    a=1297+i*11; b=207-i*.5
    d.rectangle((a,b,a+7,b+4),fill=(245,218,155,255))
    d.line((a,b+1,a+6,b+1),fill=(255,247,213,255),width=2)
# A few distant windows, barely enough to imply life beyond the pitch.
for xx,yy in [(179,485),(192,484),(487,491),(682,493),(1171,484)]:
    d.rectangle((xx,yy,xx+3,yy+2),fill=(177,123,66,130))
# final paper tooth, no synthetic framing or signature
arr=np.asarray(im).astype(np.float32); arr+=rng.normal(0,.8,(H,W,1)); im=Image.fromarray(np.uint8(np.clip(arr,0,255)))
im.save(P/'print.jpg',quality=94,subsampling=0,optimize=True)
encoded=base64.b64encode((P/'print.jpg').read_bytes()).decode()
(P/'index.html').write_text('''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>El último reflector</title><style>*{box-sizing:border-box}html{background:#151619;color:#a7a5a0}body{margin:0;min-height:100svh;display:grid;place-items:center;padding:clamp(12px,3vw,48px);font:13px Georgia,serif}figure{margin:0;width:min(100%,1150px)}img{display:block;width:100%;height:auto;max-height:83svh;object-fit:contain}figcaption{text-align:right;padding:12px 0 0;letter-spacing:.035em}</style><main><figure><img width="1600" height="1100" alt="Una cancha vacía al anochecer, con un arco distante y un único reflector encendido." src="data:image/jpeg;base64,'''+encoded+'''"><figcaption>El último reflector</figcaption></figure></main></html>''',encoding='utf-8')
