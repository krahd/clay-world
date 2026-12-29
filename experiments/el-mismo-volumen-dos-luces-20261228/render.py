"""Reconstruct the solid from two silhouette masks and ray-cast a virtual installation.
Python 3, numpy, Pillow, scipy, numba. No network or third-party visual assets.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, label
from numba import njit, prange
root=Path(__file__).parent
# Both masks are the original drawings used in El mismo volumen, thresholded at 170.
# Sample a common lattice; use the intersection (visual hull) rather than particles.
N=128; cell=.021
A=np.asarray(Image.open(root/'mask-0.png'))[::2,::2]>170
B=np.asarray(Image.open(root/'mask-1.png'))[::2,::2]>170
A=A[::-1].copy(); B=B[::-1].copy()
V=np.ascontiguousarray(A.T[:,:,None] & B[None,:,:])
# Establish the actual floor at the lowest occupied voxel.
lo=np.array([-N*cell/2,0.,-N*cell/2]); lo[1]=-np.flatnonzero(V.any(axis=(0,2)))[0]*cell
# Shadow masks calculated from the solid itself, not the supplied drawings.
Pz=V.any(axis=2).astype(np.float64); Px=V.any(axis=0).astype(np.float64)
assert np.array_equal(Pz,A.T & B.any(axis=1)[None,:]) and np.array_equal(Px,B & A.any(axis=1)[:,None])
Pz=gaussian_filter(Pz,.8); Px=gaussian_filter(Px,.8)
@njit
def hit_voxel(o,d,V,lo,cell):
    n=V.shape[0]; hi=lo+n*cell
    a=0.; b=1e9; face=0
    for k in range(3):
        if abs(d[k])<1e-12:
            if o[k]<lo[k] or o[k]>=hi[k]: return 1e9,-1,0
        else:
            t0=(lo[k]-o[k])/d[k]; t1=(hi[k]-o[k])/d[k]
            tnear=min(t0,t1); tfar=max(t0,t1)
            if tnear>a: a=tnear;face=k
            b=min(b,tfar)
    if b<=a:return 1e9,-1,0
    t=a+1e-8;p=o+t*d
    idx=np.floor((p-lo)/cell).astype(np.int64);idx=np.minimum(np.maximum(idx,0),n-1)
    step=np.ones(3,np.int64); nxt=np.empty(3); delta=np.empty(3)
    for k in range(3):
        if d[k]<0:step[k]=-1
        if abs(d[k])<1e-12:nxt[k]=1e10;delta[k]=1e10
        else:
            boundary=lo[k]+(idx[k]+(1 if step[k]>0 else 0))*cell
            nxt[k]=(boundary-o[k])/d[k];delta[k]=abs(cell/d[k])
    while t<=b:
        x,y,z=idx
        if min(x,y,z)<0 or max(x,y,z)>=n:break
        if V[x,y,z]:return t,face,-step[face]
        k=np.argmin(nxt);t=nxt[k];nxt[k]+=delta[k];idx[k]+=step[k];face=k
    return 1e9,-1,0
@njit
def sample(P,u,v):
    i=int(np.floor(u));j=int(np.floor(v)); a=u-i;b=v-j
    if i<0 or j<0 or i+1>=P.shape[0] or j+1>=P.shape[1]:return 0.
    return P[i,j]*(1-a)*(1-b)+P[i+1,j]*a*(1-b)+P[i,j+1]*(1-a)*b+P[i+1,j+1]*a*b
@njit
def pixel(o,d,V,lo,cell,Pz,Px):
    wall=-2.05
    ts=np.array([(wall-o[0])/d[0],-o[1]/d[1],(wall-o[2])/d[2]])
    k=np.argmin(ts); tw=ts[k];p=o+tw*d
    t,f,sgn=hit_voxel(o,d,V,lo,cell)
    if t<tw:
        q=o+t*d; normal=np.zeros(3);normal[f]=sgn
        # White directional sources along the two shadow axes, overhead fill.
        # Ray-test self-shadowing from the two perpendicular sources and overhead fill.
        illum=.13
        for j in range(3):
            if normal[j]>0:
                L=np.zeros(3);L[j]=1.
                blocked,_,_=hit_voxel(q+normal*1e-5,L,V,lo,cell)
                illum+=(.41 if j==0 else .32 if j==2 else .24)*(1. if blocked>1e8 else .16)
        # A small sky-visibility approximation gives the concavities depth.
        visible=0.
        for j in range(3):
            L=normal.copy()
            L[(f+1)%3]+=.65*(j-1);L[(f+2)%3]+=.55
            blocked,_,_=hit_voxel(q+normal*1e-5,L,V,lo,cell)
            if blocked>1e8:visible+=1.
        illum+=.15*visible/3.
        grain=.97+.018*np.sin(q[1]*197+q[0]*17+q[2]*71)
        return np.array([.31,.235,.145])*illum*grain
    if k==0:
        shadow=sample(Px,(p[1]-lo[1])/cell-.5,(p[2]-lo[2])/cell-.5)
        base=np.array([.90,.872,.813]); light=.92-.61*shadow
        light*=.91+.09*(1-np.exp(-(p[2]-wall)*2))
    elif k==2:
        shadow=sample(Pz,(p[0]-lo[0])/cell-.5,(p[1]-lo[1])/cell-.5)
        base=np.array([.94,.916,.868]);light=.98-.64*shadow
        light*=.91+.09*(1-np.exp(-(p[0]-wall)*2))
    else:
        base=np.array([.75,.717,.652]);light=.88-.27*np.exp(-(p[0]**2+p[2]**2)/.58)
        light*=.85+.15*(1-np.exp(-min(p[0]-wall,p[2]-wall)*2))
    grain=1+.007*np.sin(p[0]*183+p[1]*137+p[2]*207)
    return base*light*grain
@njit(parallel=True)
def render(w,h,center,right,up,d,V,lo,cell,Pz,Px,scale):
    img=np.empty((h,w,3),np.uint8)
    for y in prange(h):
        for x in range(w):
            o=center+right*((x+.5-w/2)*scale/h)+up*((h/2-y-.5)*scale/h)-d*12
            c=pixel(o,d,V,lo,cell,Pz,Px)
            for k in range(3):img[y,x,k]=np.uint8(255*min(1.,max(0.,c[k]))**(1/2.2))
    return img
if __name__=='__main__':
    import sys
    w=int(sys.argv[1]) if len(sys.argv)>1 else 1500;h=round(w*.75)
    d=np.array([-.72,-.33,-.69]);d/=np.linalg.norm(d);right=np.cross(d,np.array([0.,1.,0.]));right/=np.linalg.norm(right);up=np.cross(right,d)
    center=np.array([-.55,.98,-.55]); im=render(w,h,center,right,up,d,V,lo,cell,Pz,Px,4.12)
    Image.fromarray(im).save(root/'installation.jpg',quality=95,subsampling=0)
    print('voxels', V.sum(),'connected components',label(V)[1],'dimensions',V.shape,'both shadow projections exact on shared occupied rows',flush=True)
