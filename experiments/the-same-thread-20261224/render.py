"""Deterministic, idealised supplementary-weft cloth. No external assets."""
import math, random, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
W,H=152,106
S=10; PAD=56

def design(x,y):
    # Two vessels, slightly unequal, with a common horizon but separated by air.
    # Bowl outlines use flattened rims, curved bases, and narrow feet.
    for cx,cy,r,h in [(49,42,31,43),(110,47,25,35)]:
        u=(x-cx)/r; v=(y-cy)/h
        if abs(u)<=1 and -.16<=v<=.91:
            if v<.13:
                if (u*u+((v+.015)/.145)**2)<=1:
                    # broken elliptical rim and dark interior
                    return 'rim' if u*u+((v+.015)/.145)**2>.68 or v>.055 else 'interior'
            if v>=0:
                span=math.sqrt(max(0,1-((v-.035)/.895)**2))*.99
                if abs(u)<span:
                    return 'body'
        if .84<v<.99 and abs(u)<.25: return 'foot'
    return None

def row(y):
    marks=[design(x,y) for x in range(W)]
    # every row contains at most one supplementary thread, traversing all active marks
    # from first to last crossing. Dark interior uses intermittent exposure of ground.
    active=[i for i,m in enumerate(marks) if m and ((i+3*y)%9!=0) and (m!='interior' or (i+2*y)%5<2)]
    return marks,active

def tint(rgb,k):return tuple(max(0,min(255,round(v*k))) for v in rgb)

def render(back=False):
    rnd=random.Random(801)
    im=Image.new('RGB',(W*S+2*PAD,H*S+2*PAD),(33,32,31));d=ImageDraw.Draw(im)
    # outer fabric shadow
    d.rectangle((PAD-4,PAD-4,PAD+W*S+4,PAD+H*S+4),fill=(25,23,21))
    base=(139,109,77); weft=(186,154,112); warp=(132,104,76)
    blue=(40,83,103)
    def X(x): return PAD+(W-1-x if back else x)*S
    def Y(y): return PAD+y*S
    for y in range(H):
        marks,active=row(y); aset=set(active)
        for x in range(W):
            xx,yy=X(x),Y(y); k=1+rnd.uniform(-.105,.105)
            d.rectangle((xx,yy,xx+S-1,yy+S-1),fill=tint(base,k*.76))
            # ground weave: opposing over-under parity on reverse
            vertical=(x+y+int(back))%2==0
            if vertical:
                d.rounded_rectangle((xx+1,yy,xx+8,yy+10),3,fill=tint(warp,k))
                d.line((xx+3,yy+1,xx+3,yy+8),fill=tint(warp,k*1.22),width=1)
                d.line((xx+7,yy+1,xx+7,yy+8),fill=tint(warp,k*.74),width=1)
            else:
                d.rounded_rectangle((xx,yy+1,xx+10,yy+8),3,fill=tint(weft,k))
                d.line((xx+1,yy+3,xx+8,yy+3),fill=tint(weft,k*1.18),width=1)
                d.line((xx+1,yy+7,xx+8,yy+7),fill=tint(weft,k*.73),width=1)
        if not active:continue
        # Exactly the same thread on both sides: runs are split at every crossing.
        # At the back, all non-exposed sections between the terminal crossings become floats.
        visible=[x for x in range(active[0],active[-1]+1) if (x not in aset if back else x in aset)]
        runs=[]
        for x in visible:
            if runs and x==runs[-1][-1]+1:runs[-1].append(x)
            else:runs.append([x])
        hue=tint(blue,1+.16*math.sin(y*.23)+.045*math.sin(y*2.7))
        for run in runs:
            a,b=min(X(run[0]),X(run[-1])),max(X(run[0]),X(run[-1]))+S-1
            yy=Y(y)+5
            # long reverse floats are slack; each thread sags slightly, stays a single path
            slack=min(9,(b-a)*.012) if back else 0
            pts=[(round(a+(b-a)*j/20),round(yy+slack*math.sin(math.pi*j/20))) for j in range(21)]
            d.line([(x,v+3) for x,v in pts],fill=(60,47,38),width=7)
            d.line(pts,fill=tint(hue,.75),width=8)
            d.line([(x,v-1) for x,v in pts],fill=hue,width=5)
            d.line([(x,v-2) for x,v in pts],fill=tint(hue,1.37),width=1)
            # small yarn fibres, not disconnected strokes pretending to be whole threads
            for x in range(a+2,b,5):
                p=(x-a)/max(1,b-a); v=yy+slack*math.sin(math.pi*p)
                d.line((x,round(v)-2,x+2,round(v)+2),fill=tint(hue,1.12),width=1)
    # Warp fringe, mirrored on flip, independent deterministic seed
    rnd=random.Random(322)
    for i in range(W):
        xx=X(i)+S//2; k=rnd.uniform(.76,1.12); c=tint(warp,k)
        for top in (True,False):
            y=PAD if top else PAD+H*S-1; s=-1 if top else 1
            end=y+s*rnd.randrange(13,35); dx=rnd.randrange(-5,6)*(-1 if back else 1)
            d.line([(xx,y),(xx+dx//2,(y+end)//2),(xx+dx,end)],fill=c,width=3)
            d.line([(xx-1,y),(xx+dx-1,end)],fill=tint(c,1.18),width=1)
    return im
if __name__=='__main__':
    out=Path(sys.argv[1] if len(sys.argv)>1 else '.');out.mkdir(parents=True,exist_ok=True)
    for back in (False,True):render(back).save(out/('reverse.png' if back else 'face.png'),compress_level=9)
