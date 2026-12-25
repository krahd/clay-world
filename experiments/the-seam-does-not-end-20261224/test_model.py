from weave import *
from PIL import ImageChops
from itertools import groupby
for y in range(H):
    for x in range(W):
        top=exchange(x,y);bottom=top^1
        assert warp_over(x,y,top,bottom)
        assert not warp_over(x,y,bottom,top)
        assert surfaces(x,y)[0]!=surfaces(x,y,True)[0]
        for a in (0,1):
            if x+1<W: assert warp_over(x,y,a,a)!=warp_over(x+1,y,a,a)
            if y+1<H: assert warp_over(x,y,a,a)!=warp_over(x,y+1,a,a)
pixels=drawdown().load()
for y in range(H):
    for x in range(W):
        for wa in (0,1):
            for we in (0,1):assert bool(pixels[x*2+wa,y*2+we])==warp_over(x,y,wa,we)
assert ImageChops.difference(plate(),plate()).getbbox() is None
assert ImageChops.difference(plate(True),plate(True)).getbbox() is None
print(f'{W*H*4} crossings verified; two deterministic surface renders')

for label,lines in [('weft',([pixels[x,y] for x in range(W*2)] for y in range(H*2))),('warp',([pixels[x,y] for y in range(H*2)] for x in range(W*2)))]:
    longest=max(len(list(g)) for line in lines for _,g in groupby(line))
    assert longest==3
    print(label,'maximum same-side crossing run',longest)
