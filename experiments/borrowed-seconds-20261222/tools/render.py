"""Original procedural moving-image frames, no outside assets."""
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
W,H,N=640,400,72
x,y=np.meshgrid(np.linspace(-1.6,1.6,W),np.linspace(-1,1,H))
rng=np.random.default_rng(80821)
noise=rng.normal(0,1,(H,W))
# Multiscale coherent, fixed material grain.
from PIL import ImageFilter
raw=Image.fromarray(np.uint8(np.clip(128+30*noise,0,255)))
fine=(np.array(raw,dtype=float)-128)/30
coarse=(np.array(raw.filter(ImageFilter.GaussianBlur(2.2)),dtype=float)-128)/8
palette=np.array([[35,23,22],[71,37,33],[133,57,39],[181,101,64],[214,175,122],[97,98,86],[35,48,48]],float)
for j in range(N):
    p=2*np.pi*j/N
    # A broad moving fold interacts with irregular, finer sediment layers.
    cx=.47*np.cos(p);cy=.26*np.sin(p)
    r2=(x-cx)**2+(y-cy)**2
    twist=(2.15+.75*np.sin(p))*np.exp(-r2/.34)
    xx=cx+(x-cx)*np.cos(twist)-(y-cy)*np.sin(twist)
    yy=cy+(x-cx)*np.sin(twist)+(y-cy)*np.cos(twist)
    u=xx+.21*np.sin(2.1*yy+.5*np.sin(p))+.085*np.sin(5.5*yy-1.8*xx+p)
    v=yy+.13*np.sin(2.0*xx-.7*np.cos(p))
    q=8.6*v+2.8*np.sin(1.7*u+.4*np.sin(p))+1.2*np.sin(4.1*u-1.7*v-p)+.3*np.sin(8.0*u+4.2*v+p)
    crest=np.sin(q+.8*np.sin(p+1.2*u))
    ridge=np.exp(-((np.sin(q*.5+.47*np.sin(p)))/.33)**2)
    z=.055*crest+.13*ridge+.016*np.sin(3.4*q+.4*np.sin(7*u))+.10*np.sin(2.1*u-2.9*v+p)+.028*np.sin(11*u+2*v+p)*np.cos(3*v)
    dy,dx=np.gradient(z,2/(H-1),3.2/(W-1)); norm=np.sqrt(1+dx*dx+dy*dy)
    shade=np.clip((.55*dx-.72*dy+.65)/norm,-.3,1)
    layer=(q+1.1*np.sin(2.1*u-1.1*v)+.6*np.sin(p+u))*1.0
    a=.5+.5*np.sin(layer); b=.5+.5*np.sin(.51*layer+1.1)
    # Restrained oxide reds, chalk and cool dark deposits, not a rainbow.
    t=np.clip(.37+.32*a+.19*b+.11*np.sin(2.3*u+v),0,1)*5.9
    idx=np.floor(t).astype(int); frac=t-idx
    color=palette[idx]*(1-frac[...,None])+palette[idx+1]*frac[...,None]
    light=(.43+.70*np.maximum(shade,0)+.08*np.maximum(0,-shade))
    color=color*light[...,None]+np.maximum(0,shade-.75)[...,None]*np.array([36,30,22])+fine[...,None]*3.5+coarse[...,None]*4.4
    # Very fine exposed mineral seams.
    seam=np.exp(-((np.sin(layer*2.0+.18*np.sin(10*u)))/.085)**2)
    color+=seam[...,None]*np.array([32,26,15])*np.maximum(.25,shade)[...,None]
    vign=np.clip(1-.10*(x*x+y*y),.70,1)
    color*=vign[...,None]
    Image.fromarray(np.uint8(np.clip(color,0,255))).save(ROOT/'assets'/f'{j:03}.jpg',quality=87,subsampling=0,optimize=True)
