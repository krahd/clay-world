"""Two interleaved plain-weave layers with locally exchanged order.
A discrete crossing model, not a mechanical or tension simulation.
"""
import math, random, sys
from pathlib import Path
from PIL import Image, ImageDraw
W,H=176,120
S=10; PAD=44

def exchange(x,y):
    # A continuous edge enters at the left, divides, and rejoins near the right.
    # A second, narrow opening runs to the opposite edge. No outlined motifs.
    t=x/(W-1)
    mid=67-28*t+11*math.sin(2*math.pi*(t+.06))+5*math.sin(5*math.pi*t)
    spread=4+20*math.sin(math.pi*t)**1.4
    edge=mid+spread+1.6*math.sin(x*.39)+.8*math.sin(x*1.1)
    low=mid-spread+1.2*math.sin(x*.43)
    core=low<=y<edge
    slit=mid-1.5<=y<mid+1.5 and 20<x<129
    upper= y< 14+8*t+2*math.sin(x*.11) and x>108
    return int((core and not slit) or upper)

def warp_over(x,y,warp_layer,weft_layer):
    top=exchange(x,y)
    if warp_layer==weft_layer:return (x+y+warp_layer)%2==0
    return warp_layer==top

def surfaces(x,y,back=False):
    layer=exchange(x,y)^int(back)
    return layer, warp_over(x,y,layer,layer)^back

def tint(c,k): return tuple(max(0,min(255,round(v*k))) for v in c)

def plate(back=False):
    # Each visible cell is the exposed crossing of the layer selected by the actual matrix.
    im=Image.new('RGB',(W*S+2*PAD,H*S+2*PAD),(34,33,32));d=ImageDraw.Draw(im)
    # indigo wool and undyed ochre flax; subdued difference between yarn systems
    warp=[(182,151,111),(37,56,70)]; weft=[(205,175,133),(47,70,83)]
    r=random.Random(19); warp_noise=[r.uniform(.88,1.12) for x in range(W)]
    weft_noise=[r.uniform(.87,1.13) for y in range(H)]
    def X(x):return PAD+(W-1-x if back else x)*S
    def Y(y):return PAD+y*S
    for y in range(H):
        for x in range(W):
            layer,vert=surfaces(x,y,back);xx,yy=X(x),Y(y)
            c=warp[layer] if vert else weft[layer]
            k=(warp_noise[x] if vert else weft_noise[y])*(.96+.07*math.sin(x*2.87+y*1.67))
            other=weft[layer] if vert else warp[layer]
            d.rectangle((xx,yy,xx+S-1,yy+S-1),fill=tint(other,.61*k))
            if vert:
                d.rounded_rectangle((xx+1,yy-1,xx+8,yy+10),radius=3,fill=tint(c,k))
                d.line((xx+3,yy+1,xx+3,yy+8),fill=tint(c,k*1.22),width=1)
                d.line((xx+7,yy+1,xx+7,yy+8),fill=tint(c,k*.66),width=1)
            else:
                d.rounded_rectangle((xx-1,yy+1,xx+10,yy+8),radius=3,fill=tint(c,k))
                d.line((xx+1,yy+3,xx+8,yy+3),fill=tint(c,k*1.20),width=1)
                d.line((xx+1,yy+7,xx+8,yy+7),fill=tint(c,k*.65),width=1)
    # Two warp systems continue beyond the woven field. Their fringe is shared by both faces.
    r=random.Random(909)
    for x in range(W):
        for a in (0,1):
            for top in (True,False):
                yy=PAD if top else PAD+H*S-1; s=-1 if top else 1
                xx=X(x)+(2 if a^int(back) else 7); dx=r.randrange(-3,4); le=r.randrange(12,30)
                if back:dx=-dx
                c=tint(warp[a],warp_noise[x]);d.line([(xx,yy),(xx+dx//2,yy+s*le//2),(xx+dx,yy+s*le)],fill=c,width=2)
    return im

def drawdown():
    im=Image.new('1',(W*2,H*2));p=im.load()
    for y in range(H):
        for x in range(W):
            for wa in (0,1):
                for we in (0,1):p[x*2+wa,y*2+we]=int(warp_over(x,y,wa,we))
    return im

if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    plate().save(out/'face.png',compress_level=9)
    plate(True).save(out/'reverse.png',compress_level=9)
    drawdown().save(out/'drawdown.png')
