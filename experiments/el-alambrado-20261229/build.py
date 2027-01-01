from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
import base64
P=Path(__file__).resolve().parent
W,H=1920,1200
rng=np.random.default_rng(17381)
y,x=np.mgrid[0:H,0:W].astype(np.float32)
# The paper and black ground. The light is concentrated far away, not at the fence.
noise=rng.normal(0,1,(H,W)).astype(np.float32)
cloud=np.array(Image.fromarray(rng.integers(0,255,(23,37),dtype=np.uint8)).resize((W,H),Image.Resampling.BICUBIC),dtype=np.float32)/255-.5
light=np.exp(-((x-1390)/610)**2-((y-565)/225)**2)
haze=np.exp(-((y-575)/105)**2)*np.exp(-((x-1300)/980)**2)
vign=np.clip(((x-960)/1100)**2+((y-570)/800)**2,0,1.5)
a=np.stack([17+23*light+8*haze+7*cloud-6*vign,23+30*light+12*haze+8*cloud-7*vign,28+30*light+11*haze+8*cloud-7*vign],axis=-1)
a+=noise[...,None]*2.1
im=Image.fromarray(np.uint8(np.clip(a,0,255)),'RGB'); d=ImageDraw.Draw(im)
# Horizon, low buildings and bare edges of trees. Broken silhouette, no repeated skyline blocks.
pts=[(-5,566)]
for xx in range(0,W+12,10):
    yy=568-23*np.sin(xx*.004)-12*np.sin(xx*.014)-rng.uniform(0,17)
    if 270<xx<550: yy-=28
    if 1560<xx<1730: yy-=38
    pts.append((xx,yy))
d.polygon(pts+[(W,690),(0,690)],fill=(14,22,25))
for left,top,right in [(40,533,210),(323,510,449),(465,530,563),(1604,494,1724)]:
    d.rectangle((left,top,right,572),fill=(19,26,29))
    d.line((left,top,right,top),fill=(37,41,40),width=2)
# Playing surface in perspective. The near sideline disappears behind foreground.
field=[(330,744),(1502,573),(1875,651),(1735,1012)]
mask=Image.new('L',(W,H)); ImageDraw.Draw(mask).polygon(field,fill=255)
m=np.array(mask)>0
z=(y-573)/450
illum=np.exp(-((x-1400)/750)**2-((y-760)/245)**2)
pool=.67+.25*np.exp(-((x-1540)/320)**2-((y-725)/155)**2)+.18*np.exp(-((x-880)/240)**2-((y-715)/130)**2)
fieldcol=np.stack([24+48*illum*pool-10*z,32+65*illum*pool-13*z,30+42*illum*pool-9*z],axis=-1)
fieldcol+=noise[...,None]*3.2+cloud[...,None]*13
edge=np.minimum(1,distance_transform_edt(m)/22).astype(np.float32)
b=np.array(im); b[m]=np.uint8(np.clip(fieldcol[m]*edge[m,None]+b[m]*(1-edge[m,None]),0,255));im=Image.fromarray(b);d=ImageDraw.Draw(im)
# Uneven strokes of grass, perspective-compressed toward the distance.
for i in range(39000):
    xx=int(rng.uniform(315,W)); yy=int(rng.uniform(570,1030))
    if not m[yy,xx] or edge[yy,xx]<.6:continue
    depth=max(.05,(yy-570)/450); l=rng.uniform(1,6+12*depth)
    c=b[yy,xx].astype(float)+rng.uniform(-14,14)
    d.line((xx,yy,xx+l,yy-rng.uniform(.1,1.7)*depth),fill=tuple(np.uint8(np.clip(c,0,255))),width=1)
# White boundary chalk: long interrupted strokes, not pristine linework.
def chalk(p,q,base=(153,160,139),width=2):
    p=np.array(p);q=np.array(q);delta=q-p; L=np.linalg.norm(delta)
    for k in range(0,int(L),5):
        if rng.random()<.16: continue
        v=p+delta*(k/L); w=p+delta*(min(L,k+rng.uniform(3,7))/L)
        shade=rng.uniform(.7,1.05); c=tuple(int(t*shade) for t in base)
        d.line((*v,*w),fill=c,width=width)
chalk((427,744),(1507,590));chalk((1507,590),(1805,656));chalk((1805,656),(1676,947));chalk((1676,947),(427,744),width=3)
chalk((1015,661),(1740,797));chalk((1425,600),(1510,636));chalk((1510,636),(1698,669));chalk((1698,669),(1716,636))
# Goal, viewed obliquely. A tiny rectangle of whiteness, not the centre of the picture.
for p,q in [((1527,589),(1527,550)),((1527,550),(1603,562)),((1603,562),(1603,605)),((1527,589),(1543,596)),((1603,605),(1620,612)),((1603,562),(1620,573)),((1620,573),(1620,612))]:
    d.line((*p,*q),fill=(157,165,146),width=2)
for j in range(1,9):
    xx=1527+j*76/9; yy=550+j*12/9;d.line((xx,yy,xx+15,yy+46),fill=(86,108,91),width=1)
for j in range(1,5):d.line((1530,550+j*8,1618,573+j*8),fill=(78,101,85),width=1)
# Lamp poles. Their highlights and halation remain well behind the fence.
lamps=[(764,577,412,27),(1256,582,348,37),(1766,603,414,23)]
for xx,base,top,l in lamps:
    d.line((xx,base,xx,top),fill=(35,48,49),width=4);d.line((xx+1,base,xx+1,top),fill=(73,84,78),width=1)
    d.rectangle((xx-l//2,top-4,xx+l//2,top+3),fill=(90,110,100))
# Add diffuse lamp light without washing the whole image.
a=np.array(im).astype(np.float32)
for xx,base,top,l in lamps:
    rad=np.sqrt((x-xx)**2+(y-top)**2)
    glow=24*np.exp(-(rad/19)**2)+10*np.exp(-(rad/72)**2)+4*np.exp(-(rad/150)**2)
    a+=glow[...,None]*np.array([1,.99,.8])
im=Image.fromarray(np.uint8(np.clip(a,0,255)));d=ImageDraw.Draw(im)
for xx,base,top,l in lamps:
    for j in range(4):
        lx=xx-l/2+4+j*(l-7)/3;d.rectangle((lx-2,top-2,lx+2,top+1),fill=(233,229,191))
# Foreground: the soil is almost black; near grass etched as individual lines.
fg=[(0,769),(354,784),(770,847),(1350,1008),(1920,1090),(1920,1200),(0,1200)]
fgmask=Image.new('L',(W,H));ImageDraw.Draw(fgmask).polygon(fg,fill=255)
f=np.array(fgmask)>0; a=np.array(im); ground=np.stack([15+5*cloud,20+6*cloud,23+6*cloud],axis=-1)+noise[...,None]*2.5;a[f]=np.uint8(np.clip(ground[f],0,255));im=Image.fromarray(a);d=ImageDraw.Draw(im)
for _ in range(4800):
    xx=int(rng.uniform(0,W));yy=int(rng.uniform(765,H));
    if not f[yy,xx]:continue
    h=rng.uniform(2,15)*(yy/H)**3
    c=int(rng.uniform(21,43));d.line((xx,yy,xx+rng.uniform(-5,5),yy-h),fill=(c,int(c*1.13),int(c*1.04)),width=1)
# One continuous foreground fence plane, foreshortened horizontally.
# A homography maps lattice coordinates to the receding wall. Close left diamonds are huge.
src=np.array([[0,0],[22,0],[22,12],[0,12]],float)
dst=np.array([[-370,-110],[2010,430],[2010,1092],[-370,1470]],float)
A=[];B=[]
for (u,v),(X,Y) in zip(src,dst):
    A.extend([[u,v,1,0,0,0,-u*X,-v*X],[0,0,0,u,v,1,-u*Y,-v*Y]]);B.extend([X,Y])
h=np.linalg.solve(A,B)
def proj(u,v):
    w=h[6]*u+h[7]*v+1
    return ((h[0]*u+h[1]*v+h[2])/w,(h[3]*u+h[4]*v+h[5])/w)
# Woven chain: a wire follows zigzags, not two independent diagonal grids. A few
# bends interrupt the repetition, near the camera only.
for i in range(-2,25):
    for side in (0,1):
        points=[]
        for k in range(25):
            v=k*.5;u=i+(0.49 if (k+side)%2 else 0)+side*.49
            u+=.055*np.sin(v*1.9+i*.8)+(.15*np.exp(-((v-6.2)/1.8)**2) if i==3 else 0)
            points.append(proj(u,v))
        for k,(p,q) in enumerate(zip(points,points[1:])):
            w=max(2,int(5.8/(1+max(i,0)*.055)))
            # The black core catches a narrow intermittent reflected light.
            d.line((*p,*q),fill=(6,12,15),width=w+2)
            if rng.random()>.27:
                shade=int(30+23*np.exp(-((p[0]-1400)/470)**2)+rng.uniform(-8,6))
                d.line((p[0]+.5,p[1]-1,q[0]+.5,q[1]-1),fill=(shade,int(shade*1.11),int(shade*1.08)),width=max(1,w//3))
# Heavy fence posts: one near left third, another at the far right. Top rail only
# appears high on the right; the dark bars overlap the visual information.
for u in (2.8,12.8,21.6):
    p=proj(u,-.7);q=proj(u,12.6);w=int(31/(1+u*.075))
    d.line((*p,*q),fill=(5,11,13),width=w)
    d.line((p[0]+w*.32,p[1],q[0]+w*.32,q[1]),fill=(39,48,47),width=max(2,w//8))
# Final grain, with faint warm off-white only in highlights. No simulated film border.
a=np.array(im).astype(np.float32);a+=rng.normal(0,1.8,(H,W))[...,None]
im=Image.fromarray(np.uint8(np.clip(a,0,255)));im.save(P/'drawing.jpg',quality=95,subsampling=0,optimize=True)
enc=base64.b64encode((P/'drawing.jpg').read_bytes()).decode()
(P/'index.html').write_text('''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>El alambrado</title><style>html{background:#101416;color:#c9c9bd}body{margin:0;min-height:100svh;display:grid;place-items:center}figure{margin:0;width:min(100%,1600px);padding:clamp(0px,3vw,42px);box-sizing:border-box}img{display:block;width:100%;height:auto}figcaption{margin-top:15px;font:12px Georgia,serif;letter-spacing:.055em;text-align:right;color:#acb0a8}@media(max-width:540px){figcaption{padding-right:12px}}</style></head><body><figure><img alt="Una cancha vacía, iluminada de noche, vista a través de un tejido de alambre oscuro. Los postes y el tejido se interponen entre la mirada y el campo verde." src="data:image/jpeg;base64,'''+enc+'''"><figcaption>El alambrado</figcaption></figure></body></html>''',encoding='utf-8')
