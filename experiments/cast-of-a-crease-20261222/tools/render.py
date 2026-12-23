"""Matched-angle cast study. Inherited rasteriser, alternate void field.
Run with Python 3.13, numpy 2.3.5, numba 0.65.1, Pillow 12.3.0, scipy 1.16+.
"""
import argparse, math, json
from pathlib import Path
import numpy as np
from numba import njit, prange, set_num_threads
from scipy.ndimage import label
from PIL import Image
import inherited_render as base

@njit(parallel=True)
def orbit(f, cut, size, angle):
    im=np.empty((size,size,3),np.uint8)
    d=np.array([-math.sin(angle)*.96,-.28,-math.cos(angle)*.96]);d=d/np.sqrt((d*d).sum())
    r=np.array([-d[2],0.,d[0]]);r=r/np.sqrt((r*r).sum());up=np.cross(r,d)
    for j in prange(size):
        for i in range(size):
            u=(i+.5-size/2)/size*3.25;v=(size/2-j-.5)/size*3.25
            o=-d*4.8+r*u+up*(v-.04)
            a,b,c=base.pixel(f,o[0],o[1],o[2],d[0],d[1],d[2],cut)
            im[j,i,0]=a;im[j,i,1]=b;im[j,i,2]=c
    return im

@njit(parallel=True)
def outer_field():
    f=np.empty((base.N,base.N,base.N),np.float32)
    for i in prange(base.N):
        x=base.LO+i*base.STEP
        for j in range(base.N):
            y=base.LO+j*base.STEP
            for k in range(base.N):
                z=base.LO+k*base.STEP;xx=x+.13*y+.055*math.sin(3*z+1.2*y);yy=y+.04*math.sin(4*x-2*z);zz=z+.10*math.sin(2*y+1.8*x)
                outer=((abs(xx)/1.27)**3.2+(abs(yy)/.99)**3.2+(abs(zz)/1.02)**3.2)**(1/3.2)-1
                f[i,j,k]=max(outer*.87+.017*math.sin(8*x+3*y)*math.sin(6*z-4*y)+.009*math.sin(19*x+13*z)*math.sin(15*y),-y-.91)
    return f

def folded(original):
    # A single folded, tapering sheet of space, interrupted by two pinches.
    # Re-evaluate inherited exterior expression, not min(solid,void): the
    # latter has an internal zero on the material/void interface.
    outer=outer_field()
    x,y,z=np.ogrid[-2:2:145j,-2:2:145j,-2:2:145j]
    a=x+.14*z;b=z-.13*x
    theta=np.arctan2(b/.91,a/1.22)
    radius=np.sqrt((a/1.22)**2+(b/.91)**2)
    rim=radius-(.94+.09*np.sin(3*theta+.65)+.055*np.cos(5*theta-1.1))
    wave=.34*np.sin(2.9*x+1.6*z)+.26*np.sin(3.8*z-1.15*x)+.15*x*z
    dx=.34*2.9*np.cos(2.9*x+1.6*z)-.26*1.15*np.cos(3.8*z-1.15*x)+.15*z
    dz=.34*1.6*np.cos(2.9*x+1.6*z)+.26*3.8*np.cos(3.8*z-1.15*x)+.15*x
    thick=.055+.16*np.sqrt(np.clip(-rim,0,1))*(.72+.28*np.cos(3*x-4*z))
    d=(np.abs(y-wave)/np.sqrt(1+dx*dx+dz*dz)-thick)
    # Elliptical pinches leave two holes in the cast, not added decoration.
    h1=(np.sqrt(((x+.42)/.20)**2+((z-.12)/.15)**2)-1)*.15
    h2=(np.sqrt(((x-.48)/.15)**2+((z+.25)/.24)**2)-1)*.15
    v=np.maximum(np.maximum(d,rim*.80),np.maximum(-h1,-h2))
    f=np.empty_like(original);f[...,0]=np.maximum(outer,-v);f[...,1]=np.maximum(outer,v)
    return f

def stats(f):
    a=f[...,0]<0;b=f[...,1]<0
    labels,n=label(b);sizes=np.bincount(labels.ravel())[1:]
    return {'solid':int(a.sum()),'cast':int(b.sum()),'overlap':int((a&b).sum()),'components':int(n),'largest':int(max(sizes)), 'occupied':int((a|b).sum())}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--count',type=int,default=24);p.add_argument('--size',type=int,default=512);p.add_argument('--preview',action='store_true');a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True);set_num_threads(8);old=base.makefield();new=folded(old)
    print(json.dumps({'original':stats(old),'fold':stats(new)}),flush=True)
    for mode,f,cut in [('channels',old,-1.24),('fold',new,-1.24),('clay',new,1.24),('section',new,0.)]:
        angles=[0,6,12,18] if a.preview else range(a.count)
        for i in angles:
            name=f'{mode}-{i:02d}.jpg';angle=.34+2*math.pi*i/a.count
            Image.fromarray(orbit(f,cut,a.size,angle)).save(a.out/name,quality=91,subsampling=0,optimize=True);print(name,flush=True)
