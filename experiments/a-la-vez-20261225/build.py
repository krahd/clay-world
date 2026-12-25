"""Rasterise the two authored profiles, couple occupied lengths, build a standalone diptych."""
from pathlib import Path
from io import BytesIO
from fractions import Fraction as F
import json,sys
from PIL import Image
import cairosvg
HERE=Path(__file__).resolve().parent
W,H=480,620

def rows(name):
    im=Image.open(BytesIO(cairosvg.svg2png(url=str(HERE/name),output_width=W,output_height=H))).convert('RGBA').getchannel('A')
    result=[]
    for y in range(H):
        spans=[]; start=None
        for x in range(W+1):
            active=x<W and im.getpixel((x,y))>=128
            if active and start is None: start=x
            elif not active and start is not None: spans.extend([start-W//2,x-W//2]);start=None
        result.append(spans)
    return result

def profile(intervals,reverse=False):
    spans=list(zip(intervals[::2],intervals[1::2]))
    if reverse: spans=[(b,a) for a,b in reversed(spans)]
    total=sum(abs(b-a) for a,b in spans);q=F(0);out=[]
    for a,b in spans:
        nxt=q+F(abs(b-a),total);out.append((q,nxt,a,b));q=nxt
    return out

def coupled(xs,zs):
    if not xs or not zs:return []
    xp,zp=profile(xs),profile(zs,True)
    cuts=sorted({F(k,16) for k in range(17)} | {p[1] for p in xp+zp})
    out=[]
    for lo,hi in zip(cuts,cuts[1:]):
        def bounds(prof):
            p,q,a,b=next(v for v in prof if v[0]<=lo and hi<=v[1])
            vals=[F(a)+(b-a)*(f-p)/(q-p) for f in (lo,hi)]
            return [float(min(vals)),float(max(vals))]
        out.append(bounds(xp)+bounds(zp))
    return out

def data():return [coupled(x,z) for x,z in zip(rows('person.svg'),rows('chair.svg'))]

def build(output):
    template=(HERE/'template.html').read_text(encoding='utf-8'); assert template.count('__SECTIONS__')==1
    Path(output).write_text(template.replace('__SECTIONS__',json.dumps(data(),separators=(',',':'))),encoding='utf-8')
if __name__=='__main__':build(sys.argv[1])
