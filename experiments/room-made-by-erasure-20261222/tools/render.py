"""Seven fixed inscription sites: new inscriptions erase earlier ones locally.
All image assets are generated from the original procedural ceramic material.
"""
from pathlib import Path
import argparse, numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
from material import setup
ROOT=Path(__file__).resolve().parents[1]
ORDER=[3,4,2,5,1,6,0]

def slot(i):return ORDER[i%7]

def make_mask(glyph,y,x,i):
    s=slot(i); cy=340+(s-3)*57
    # Deliberate slight registration error on each reinscription.
    shift=round(9*np.sin(i*2.39996)); dy=round(2*np.cos(i*1.732))
    x0=173+shift; y0=cy-21+dy
    m=np.zeros_like(y);m[y0:y0+43,x0:x0+614]=glyph
    return gaussian_filter(m,.45)

def generate(output, samples=False):
    output.mkdir(parents=True,exist_ok=True)
    y,x,cover,height,tint,bg,base,glyph,big,mid,fine=setup('red')
    active=[None]*7; ghosts=np.zeros_like(y); damage=np.zeros_like(y)
    rng=np.random.default_rng(1139)
    for frame in range(144):
        # Frame 0 is blank; 1..7 fill the sites; 8..143 alternate erasure and writing.
        i=frame-1 if frame<=7 else 7+(frame-8)//2
        s=slot(i); cy=340+(s-3)*57
        erase=frame>=8 and frame%2==0
        if erase:
            ghosts+=active[s]*.28
            # Erasure makes a shallow worn patch with horizontal tool marks.
            w=np.exp(-((y-cy)/24)**8-((x-480)/326)**8)
            scratch=(.5+.5*np.sin(y*2.4+mid*2+float(rng.uniform(0,6.28))))**5
            damage+=w*(.35+.65*scratch)
            active[s]=None
        elif frame>0:
            active[s]=make_mask(glyph,y,x,i)
        if samples and frame not in (0,7,8,9,72,73,142,143):continue
        current=sum((a for a in active if a is not None),np.zeros_like(y))
        wear=np.minimum(damage/8,1)
        residue=1-np.exp(-ghosts*.42)
        h=height-2.2*current-.85*residue-2.3*wear
        gy,gx=np.gradient(h);normal=1/np.sqrt(1+gx*gx+gy*gy)
        illumination=.64+(gx*.52+gy*.73+.55)*normal*.55
        ambient=1-.26*current-.13*residue-.15*wear
        v=np.clip((base[None,None,:]+tint[...,None])*illumination[...,None]*ambient[...,None],0,255)
        out=bg*(1-cover[...,None])+v*cover[...,None]
        Image.fromarray(np.clip(out,0,255).astype('uint8')).save(output/f'{frame:03}.jpg',quality=88,subsampling=0,optimize=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--sample',action='store_true');p.add_argument('--output',type=Path,default=ROOT/'assets');a=p.parse_args();generate(a.output,a.sample)
