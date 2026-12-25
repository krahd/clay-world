"""Single impulse, radial linear gravity-capillary wave, and a fixed slit recording time.
The surface is not a calibrated photographic model. No photographs are used.
"""
import argparse
from pathlib import Path
import numpy as np
from scipy.special import j1
from scipy.ndimage import map_coordinates
from PIL import Image

# metres, seconds, rad/m
DEPTH=.032
G=9.81
CAP=7.25e-5
SIGMA=.0055

def wave_table():
    k=np.linspace(0.05,760,1000)
    omega=np.sqrt((G*k+CAP*k**3)*np.tanh(k*DEPTH))
    r=np.linspace(0,1.55,1250)
    t=np.linspace(0,4.65,1400)
    # Gaussian initial vertical velocity; differentiated Hankel integral.
    # The derivative vanishes at r=0 and at t=0.
    w=k*k*np.exp(-.5*(SIGMA*k)**2)/omega
    B=-j1(r[:,None]*k[None,:])*w[None,:]
    temporal=np.sin(omega[:,None]*t[None,:])*np.exp(-3.2e-6*k[:,None]**2*t[None,:])
    slope=(B@temporal)*(k[1]-k[0])*.000026
    return slope,r,t

def sample_time(x,mode):
    if mode=='slit': return -.20+2.8*(x+.75)/1.5
    if mode=='scan': return -.10+4.25*(x+.75)/1.5
    if mode=='reverse': return 4.15-4.25*(x+.75)/1.5
    if mode=='frozen': return np.full_like(x,1.48)
    raise ValueError(mode)

def render(width=1800,mode='slit',light='window'):
    height=round(width*0.71)
    y,x=np.mgrid[:height,:width].astype(float)
    x=(x+.5)/width*1.5-.75
    y=(y+.5)/width*1.5-.5325
    xx=x+.40 if mode!='slit' else np.full_like(x,.12); yy=y-.018
    r=np.hypot(xx,yy)
    t=sample_time(x,mode)
    table,rs,ts=wave_table()
    dr=map_coordinates(table,[r/rs[-1]*(len(rs)-1),np.maximum(t,0)/ts[-1]*(len(ts)-1)],order=1,mode='nearest')
    # Small pre-existing long waves: environmental surface, not additional impacts.
    physical_x = x if mode!='slit' else np.full_like(x,-.28)
    p=11*physical_x+7*y
    q=33*y+12*physical_x-1.5*t
    dx=dr*xx/np.maximum(r,1e-9)+.00025*11*np.cos(p)+.000045*12*np.cos(q)
    dy=dr*yy/np.maximum(r,1e-9)+.00025*7*np.cos(p)+.000045*33*np.cos(q)
    # Near-normal orthographic viewing; reflection slopes approximately twice normal slope.
    u=-2*dx+.065+.021*physical_x; v=-2*dy-.037+.020*y
    if light=='window':
        # Soft slit of light in an otherwise dark reflected environment.
        strip=np.exp(-((u+.002)/.035)**2)*np.exp(-((v-.008)/.25)**4)
        rim=np.exp(-((u-.115)/.045)**2-((v+.032)/.13)**2)
        glow=.77*strip+.15*rim
    else:
        glow=.60*np.exp(-((u+.01)/.045)**2-((v-.01)/.07)**2)
    vign=np.exp(-.65*(physical_x*physical_x+y*y))
    # restrained warm reflected white against slate-black water
    base=np.array([.009,.017,.023]); white=np.array([.77,.83,.80])
    rgb=(base[None,None,:]+glow[:,:,None]*white[None,None,:])*vign[:,:,None]
    # Linear-to-display conversion; deterministic low amplitude sensor grain.
    rgb=np.clip(rgb,0,1)**(1/2.2)
    rng=np.random.default_rng(4131)
    rgb+=rng.normal(0,.0038,(height,width,1))
    return Image.fromarray(np.uint8(np.clip(rgb*255+.5,0,255)))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--width',type=int,default=1800);p.add_argument('--mode',choices=['scan','reverse','frozen','slit'],default='slit');p.add_argument('--light',choices=['window','spot'],default='window');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.parent.mkdir(parents=True,exist_ok=True);render(a.width,a.mode,a.light).save(a.output,compress_level=9)
