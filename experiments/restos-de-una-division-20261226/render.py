"""Deterministic digital print: pigment, abrasion and incised marks. No source images."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
import sys
W,H=1800,1250
rng=np.random.default_rng(82411)
y,x=np.mgrid[:H,:W].astype(np.float32)
def noise(w,h):
    a=rng.normal(0,1,(h,w)).astype(np.float32)
    return np.asarray(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC))
def mask(): return Image.new('L',(W,H))
def stroke(img,points,width=2,fill=255):
    # imperfect pressure and slight irregularity along hand-drawn paths
    d=ImageDraw.Draw(img); pts=[]
    for (x0,y0),(x1,y1) in zip(points,points[1:]):
        n=max(2,int(np.hypot(x1-x0,y1-y0)/7))
        for t in np.linspace(0,1,n,endpoint=False):
            pts.append((x0+(x1-x0)*t+rng.normal(0,.55),y0+(y1-y0)*t+rng.normal(0,.55)))
    pts.append(points[-1]); d.line(pts,fill=fill,width=width,joint='curve')
def smooth(img,s): return np.asarray(img.filter(ImageFilter.GaussianBlur(s)),dtype=np.float32)/255
# green-grey enamel over a wooden writing surface. The image is a close crop, not a photo.
large=noise(12,9); mid=noise(91,61); fine=noise(630,410)
grains=noise(200,900); broad=noise(9,145)
light=1.0+0.11*np.exp(-((x-520)/1000)**2-((y-250)/850)**2)-.13*(x/W)-.09*(y/H)
paint=np.array([63,85,80],dtype=np.float32)[None,None,:]+(2.7*large+2.0*mid+1.25*fine)[...,None]
wood=np.array([152,111,70],dtype=np.float32)[None,None,:]+(10*broad+6*grains+3*mid)[...,None]
# Abraded expanse made by years of forearms and hands. Asymmetric, not rectangular.
wearfield=(1.12*np.exp(-((x-1110)/500)**2-((y-800)/260)**2)+.64*np.exp(-((x-1240)/630)**2-((y-1020)/115)**2)+.73*np.exp(-((x-260)/190)**2-((y-1060)/230)**2))
wearfield+=.095*large+.085*mid+.035*fine+.075*broad
exposure=np.clip((wearfield-.62)*2.9,0,1)
# Lower edge, with nicks in the coating.
edge=1152+2*np.sin(x/57)+1*np.sin(x/19)+1.4*noise(150,1)
edgewear=np.clip((y-edge+17+6*mid+4*fine)/35,0,1)
exposure=np.maximum(exposure,edgewear)
base=paint*(1-exposure[...,None])+wood*exposure[...,None]
# Long wood fibers revealed only where the pigment has been lost.
base+=((np.sin(y*1.12+1.5*np.sin(x/150)+mid*.55)*1.7)*exposure)[...,None]
# A dense group of nearly erased inscriptions, and a more deliberate surviving one.
ink=mask(); cuts=mask(); old=mask(); pits=mask()
for i in range(1150):
    cx,cy=(rng.normal(1075,340),rng.normal(760,210)) if i<880 else (rng.uniform(80,1720),rng.uniform(55,1110))
    ln=rng.lognormal(3.45,.95); ang=rng.normal(-.30,.55) if i<880 else rng.uniform(0,6.28)
    pts=[(cx+np.cos(ang)*ln*t,cy+np.sin(ang)*ln*t+3*np.sin(t*3)) for t in (0,.25,.6,1)]
    stroke(old if i<880 else cuts,pts,int(rng.integers(1,4)),int(rng.integers(15,115)))
# Distinct handwriting: division with conflicting corrections and a small margin drawing.
# Freehand vector strokes, not a font. The original arithmetic 84 / 7 has been worked over.
glyphs={
 '8':[[(.5,.46),(.14,.22),(.22,.04),(.65,.03),(.84,.23),(.58,.45),(.19,.69),(.16,.91),(.55,1),(.84,.83),(.79,.63),(.5,.46)]],
 '4':[[(.6,.04),(.09,.65),(.87,.61)],[(.65,.15),(.62,1)]],
 '7':[[(.08,.09),(.87,.03),(.48,.52),(.34,1)],[(.17,.53),(.68,.49)]],
 '1':[[(.17,.22),(.57,.03),(.48,.98)]],
 '2':[[(.09,.22),(.29,.02),(.68,.06),(.83,.27),(.61,.52),(.18,.86),(.82,.96)]],
 '3':[[(.1,.13),(.6,.03),(.83,.22),(.52,.46),(.83,.67),(.74,.89),(.33,1),(.09,.84)]],
 '0':[[(.47,.03),(.18,.17),(.11,.56),(.22,.91),(.61,.99),(.84,.72),(.88,.31),(.67,.05),(.47,.03)]],
}
def digit(img,g,xx,yy,s,width=3,opacity=185,tilt=0):
    for path in glyphs[g]:
        if g in '8023':
            # Rounded bends in the pencilled digits, with unequal segment lengths.
            a=np.asarray(path,dtype=float); ext=np.vstack([a[0],a,a[-1]])
            curved=[]
            for i in range(len(a)-1):
                p0,p1,p2,p3=ext[i:i+4]
                for t in np.linspace(0,1,7,endpoint=False):
                    curved.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t))
            path=curved+[a[-1]]
        stroke(img,[(xx+s*(a+tilt*b), yy+s*b) for a,b in path],width,opacity)
# Luminous incisions, grouped to the left; not centered.
for g,xx,yy,s in [('8',302,292,105),('4',406,301,100),('7',589,300,98),('1',597,440,80),('2',660,447,83),('7',329,459,79),('1',315,599,78),('4',376,602,81),('1',323,730,77),('4',389,735,73),('0',395,862,70)]:
    digit(cuts,g,xx,yy,s,3,185, -.04)
for pts in [[(554,289),(553,351),(551,409)],[(551,409),(650,407),(744,404)],[(308,564),(390,559),(469,561)],[(317,827),(391,825),(467,820)]]:
    stroke(cuts,pts,3,186)
# Earlier, nearly obliterated correction, and the mark that cannot be resolved.
digit(old,'3',666,445,82,4,175,.09)
for i in range(22):
    cx=rng.uniform(640,740);cy=rng.uniform(430,550)
    stroke(old,[(cx,cy),(cx+rng.uniform(-42,55),cy+rng.uniform(-31,23))],int(rng.integers(1,4)),int(rng.integers(100,205)))
# Ghost of a blue-ink square in another hand, crossed by worn diagonal lines.
for pts in [[(1126,262),(1273,257),(1281,398),(1131,403),(1126,262)],[(1202,260),(1205,398)],[(1129,330),(1277,325)],[(1132,397),(1275,262)]]:
    stroke(ink,pts,3,118)
for i in range(88):
    cx=rng.uniform(1080,1430);cy=rng.uniform(235,430)
    if rng.random()<.65: stroke(old,[(cx,cy),(cx+rng.uniform(-90,70),cy+rng.uniform(-25,39))],int(rng.integers(1,3)),int(rng.integers(35,100)))
# Small chips / clustered pencil punctures at the lower left, separate from main composition.
d=ImageDraw.Draw(pits)
for i in range(290):
    cx,cy=(rng.normal(250,140),rng.normal(1030,105)) if i<210 else (rng.uniform(80,1720),rng.uniform(40,1135))
    r=rng.choice([1,1,1,2,3,5],p=[.27,.22,.16,.19,.12,.04]); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=int(rng.integers(40,190)))
# Translate incisions to pigments and shallow directional relief. Loss of ink in worn regions.
oldf=smooth(old,.5)*(1-.25*exposure); cutf=smooth(cuts,.42); pitf=smooth(pits,.33); inkf=smooth(ink,.42)*(1-.75*exposure)
base=base*(1-.44*inkf[...,None])+np.array([21,33,54])* .44*inkf[...,None]
base=base*(1-.45*oldf[...,None])+wood*.45*oldf[...,None]
revealed=np.clip(cutf*.78+pitf*.65,0,1)
base=base*(1-revealed[...,None])+wood*revealed[...,None]
height=-1.5*cutf-.8*pitf-.25*oldf
relief=(np.roll(height,1,axis=0)-np.roll(height,-1,axis=0))*.8+(np.roll(height,1,axis=1)-np.roll(height,-1,axis=1))*.38
base+=relief[...,None]*24
# Long fine abrasion traces through the exposed fibres.
base-=((smooth(old,.28)*exposure)*13)[...,None]
base*=light[...,None]
# Bottom edge has a slight bevel and dark region beyond the material.
bevel=np.clip((y-edge-17)/36,0,1); base*=1-.48*bevel[...,None]
void=np.clip((y-edge-47)/4,0,1)
base=base*(1-void[...,None])+np.array([24,25,23])*void[...,None]
base+=rng.normal(0,.65,(H,W,1)).astype(np.float32)
Image.fromarray(np.uint8(np.clip(base,0,255))).save(sys.argv[1],optimize=True)
