"""Rasterise authored profiles and embed the horizontal cross sections."""
from pathlib import Path
from io import BytesIO
import json, sys
from PIL import Image
import cairosvg
HERE=Path(__file__).resolve().parent
W,H=480,620

def rows(name):
    png=cairosvg.svg2png(url=str(HERE/name),output_width=W,output_height=H)
    im=Image.open(BytesIO(png)).convert('RGBA').getchannel('A')
    result=[]
    for y in range(H):
        intervals=[]; start=None
        for x in range(W+1):
            active=x<W and im.getpixel((x,y))>=128
            if active and start is None: start=x
            elif not active and start is not None:
                intervals.extend([start-W//2,x-W//2]); start=None
        result.append(intervals)
    return result

def data():
    a,b=rows('person.svg'),rows('chair.svg')
    # A projection of one fixed volume must have the same vertical support in both views.
    # Only rows occupied by both profiles are used; endpoints differ at most a few edge rows.
    return [[x,y] if x and y else [[],[]] for x,y in zip(a,b)]

def build(output):
    text=(HERE/'template.html').read_text(encoding='utf-8')
    assert text.count('__SECTIONS__')==1
    Path(output).write_text(text.replace('__SECTIONS__',json.dumps(data(),separators=(',',':'))),encoding='utf-8')
if __name__=='__main__': build(sys.argv[1])
