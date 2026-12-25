"""Original fictional impressed clay, deterministic height field and directional light."""
import numpy as np
from PIL import Image
from pathlib import Path
import sys
W,H=1000,760

def smooth(t):
    t=np.clip(t,0,1); return t*t*(3-2*t)
def field():
    rng=np.random.default_rng(376351)
    y,x=np.mgrid[:H,:W].astype(np.float32)
    X=(x-W/2)/420; Y=(y-H/2)/294
    a=np.arctan2(Y,X)
    r=(np.abs(X+.15*Y)**2.8+np.abs(Y-.11*X)**2.8)**(1/2.8)
    rim=1+0.066*np.sin(3*a+.2)+.023*np.sin(7*a-1.6)+.011*np.sin(15*a+.6)+.005*np.sin(31*a)
    q=np.minimum((rim-r)*294, 265+(x-W/2)*.56-(y-H/2)*.63+5*np.sin(x*.043))
    mask=smooth((q+0.4)/1.5)
    def noise(size):
        im=Image.fromarray(rng.random((size,size),dtype=np.float32))
        return np.asarray(im.resize((W,H),Image.Resampling.BICUBIC))-.5
    n1,n2,n3,n4=noise(9),noise(30),noise(125),noise(400)
    # Rounded slab, subtly uneven pressed face.
    h=14*smooth(q/(15+4*np.sin(a*3)))+3.6*n1+2*n2+.45*n3+.18*n4
    h*=mask
    patina=.6*n1+.5*n2+.26*n3+.12*n4
    # Each mark is a fictional local ridge field, not an image of a person's print.
    # Nonuniform impressions, partly obliterated where later contacts overlap.
    contacts=[(-282,-182,65,87,-.74,.62),(-165,-172,55,96,-.24,.35),(70,-224,73,95,1.37,.56),(235,-96,85,93,1.08,.85),(-83,-25,90,125,-.86,.85),(-15,50,75,113,.32,1.0),(54,90,68,94,-.37,.72),(178,176,54,80,1.91,.52),(5,-22,86,113,.95,.55),(-263,114,52,92,-1.65,.28)]
    coverage=np.zeros_like(h); impressions=[]
    for i,(cx,cy,rx,ry,ang,pressure) in enumerate(contacts):
        u=(x-W/2-cx)*np.cos(ang)+(y-H/2-cy)*np.sin(ang)
        v=-(x-W/2-cx)*np.sin(ang)+(y-H/2-cy)*np.cos(ang)
        rho=np.sqrt((u/rx)**2+(v/ry)**2)
        env=smooth((1-rho)/.28)*smooth(q/13)
        # Ridge loops have off-centre cores, local curvature and irregular breaks.
        du=u+rx*(.16*np.sin(i*2.3))+.11*v+2*n2
        dv=v-ry*.27+.0029*u*u+2*n3
        rr=np.sqrt(du*du+((dv+np.maximum(0,dv)*(.65 if i%3==1 else -.28))*.68)**2+4) if i%3!=2 else dv+.005*du*du+.08*du
        phase=rr*(2*np.pi/(3.75+.55*np.sin(i)))+.32*np.sin(u*.18+v*.044)+.18*n3
        ridges=(.5+.5*np.cos(phase))**3.2
        broken=smooth((n3+.37+.12*np.sin(v*.27+i))/0.3)
        detail=-pressure*(.22+.91*ridges*broken)*env
        # Later fingers compress some of the preceding ridges rather than summing indefinitely.
        h=h*(1-.57*env)+ (14*smooth(q/(15+4*np.sin(a*3)))+3.6*n1+2*n2+.45*n3+.18*n4-1.15*pressure*env+detail)*(.57*env) + detail*.58
        patina-=pressure*env*(.055+.07*ridges)
        coverage=np.maximum(coverage,env)
        impressions.append(env)
    # Surface scratches and trapped mineral grains, not a printed fingerprint texture.
    for i in range(20):
        cx,cy=rng.uniform(-330,330),rng.uniform(-225,225); ang=rng.uniform(0,2*np.pi)
        u=(x-W/2-cx)*np.cos(ang)+(y-H/2-cy)*np.sin(ang); v=-(x-W/2-cx)*np.sin(ang)+(y-H/2-cy)*np.cos(ang)
        cut=np.exp(-(v+.005*u*u)**2/0.38)*np.exp(-(u/rng.uniform(6,22))**4)*smooth(q/15)
        h-=.34*cut; patina-=.09*cut
    h*=mask
    grain=rng.normal(0,.012,(H,W)).astype(np.float32)
    rgb=np.stack([.56+.13*patina,.36+.105*patina,.245+.083*patina],-1)+grain[...,None]
    bg=np.stack([.115+.022*n1,.108+.021*n1,.099+.019*n1],-1)+grain[...,None]*.36
    return h.astype(np.float32),mask,rgb,bg,coverage

def frames(out):
    out.mkdir(parents=True,exist_ok=True)
    z,m,rgb,bg,cov=field(); gy,gx=np.gradient(z)
    norm=np.sqrt(1+gx*gx+gy*gy)
    nx,ny,nz=-gx/norm,-gy/norm,1/norm
    # Approximate directional self-shadowing including the silhouette on the table.
    for i in range(25):
        a=2*np.pi*i/24-.83
        lx,ly=np.cos(a)*.92,np.sin(a)*.92; lz=.392
        if i==24: lx,ly,lz=0.,0.,1.
        direct=np.maximum(0,nx*lx+ny*ly+nz*lz)
        shadow=np.ones_like(z)
        for step in (1,2,3,4,6,8,11,15,20,27,35,46,59,74):
            zz=np.roll(z,(-round(ly/.92*step),-round(lx/.92*step)),axis=(0,1))
            if step>0:
                shadow=np.minimum(shadow,1-smooth((zz-z-step*lz/.92+.24)/1.7))
        # a restrained raking light, diffuse fill, matte mineral finish
        intensity=.36+.92*direct*shadow if i!=24 else .39+.34*direct*shadow
        clay=rgb*intensity[...,None]
        # Ground shadow is softened by broad ambient light; no outer drop-shadow effect.
        ground=bg*(.68+.32*shadow[...,None])
        color=clay*m[...,None]+ground*(1-m[...,None]); color=np.clip(color,0,1)
        # Gentle exposure curve, keep dark detail.
        color=np.clip(color**.84,0,1)
        Image.fromarray((color*255+.5).astype(np.uint8)).save(out/f'{i:02}.jpg',quality=92,subsampling=0,optimize=True)
if __name__=='__main__': frames(Path(sys.argv[1]))
