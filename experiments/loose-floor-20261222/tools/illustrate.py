#!/usr/bin/env python3
"""Rasterise projected triangles for a static *design reference*, not WebGL QA."""
import sys,json
from pathlib import Path
import numpy as np
from numba import njit
from PIL import Image
@njit(cache=True)
def raster(tris,bg,w,h):
    im=np.empty((h,w,3),np.float32);im[:]=bg;zbuf=np.full((h,w),2,np.float32)
    for t in tris:
        ax=(t[0,0]+1)*w*.5;ay=(1-t[0,1])*h*.5;bx=(t[1,0]+1)*w*.5;by=(1-t[1,1])*h*.5;cx=(t[2,0]+1)*w*.5;cy=(1-t[2,1])*h*.5
        det=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(det)<1e-8:continue
        for y in range(max(0,int(min(ay,by,cy))),min(h,int(max(ay,by,cy))+1)):
            for x in range(max(0,int(min(ax,bx,cx))),min(w,int(max(ax,bx,cx))+1)):
                a=((by-cy)*(x+.5-cx)+(cx-bx)*(y+.5-cy))/det;b=((cy-ay)*(x+.5-cx)+(ax-cx)*(y+.5-cy))/det;c=1-a-b
                if a<0 or b<0 or c<0:continue
                z=a*t[0,2]+b*t[1,2]+c*t[2,2]
                if z<zbuf[y,x] and z>=-1 and z<=1:
                    zbuf[y,x]=z
                    for ch in range(3):im[y,x,ch]=a*t[0,3+ch]+b*t[1,3+ch]+c*t[2,3+ch]
    return im
src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
for p in sorted(src.glob('*.bin')):
    d=json.loads(p.with_suffix('.json').read_text());bg=np.array([int(d['bg'][i:i+2],16)/255 for i in (0,2,4)],dtype=np.float32);tris=np.fromfile(p,dtype=np.float32).reshape(-1,3,6)
    aspect=d.get('aspect',1.5);im=raster(tris,bg,round(800*aspect),800);img=Image.fromarray(np.clip(im*255,0,255).astype('uint8')).resize((round(600*aspect),600),Image.Resampling.LANCZOS);img.save(out/(p.stem+'.png'));print(p.stem,d['triangles'])
