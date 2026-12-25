"""Render the two rolling exposures of one authored room. No external assets."""
from pathlib import Path
import numpy as np
from PIL import Image
import argparse

# Coordinates are metres. Camera is static. Only the chair moves.
W,H=960,720
CAM=np.array([0.,1.34,-3.65],dtype=np.float32)
TARGET=np.array([0.,.83,1.6],dtype=np.float32)
F=(TARGET-CAM); F/=np.linalg.norm(F)
R=np.cross([0.,1.,0.],F); R/=np.linalg.norm(R)
U=np.cross(F,R)
# Chair local-coordinate boxes: seat, tapered-ish square legs, stretchers,
# side stiles and horizontal back slats. Hand-built model, not stock geometry.
CHAIR=[
 ((-.29,.44,-.25),(.29,.49,.25),4),
 ((-.26,.02,-.23),(-.20,.45,-.17),5),((.20,.02,-.23),(.26,.45,-.17),5),
 ((-.26,.02,.18),(-.20,1.02,.24),5),((.20,.02,.18),(.26,1.02,.24),5),
 ((-.23,.22,-.20),(.23,.255,-.16),5),
 ((-.25,.22,-.20),(-.21,.255,.21),5),((.21,.22,-.20),(.25,.255,.21),5),
 ((-.25,.88,.18),(.25,.975,.24),4),
 ((-.24,.73,.18),(.24,.79,.23),4),
]
# Right handed room, plaster and dark stone tile. Small recess and window reveal.
ROOM=[((-4.6,-.12,-3.6),(4.6,0.,4.25),1),
      ((-4.6,0.,4.25),(4.6,4.1,4.4),2),
      ((-4.75,0.,-3.6),(-4.6,4.1,4.4),3),
      ((4.6,0.,-3.6),(4.75,4.1,4.4),3),
      ((-4.6,0.,4.17),(4.6,.095,4.25),6),
      ((-4.6,0.,-3.6),(-4.52,.095,4.17),6),
      ((4.52,0.,-3.6),(4.6,.095,4.17),6)]

def position(t):
    q=np.clip((t-.445)/.11,0,1)
    q=q*q*(3-2*q)
    # a single continuous movement across the floor; no duplicate chair objects
    return -1.17+2.34*q

def box_hit(o,d,lo,hi):
    inv=1/np.where(np.abs(d)<1e-7,np.where(d>=0,1e-7,-1e-7),d)
    a=(lo-o)*inv;b=(hi-o)*inv
    near=np.minimum(a,b);far=np.maximum(a,b)
    n=near.max(axis=-1); f=far.min(axis=-1)
    t=np.where((f>=np.maximum(n,.0001)) & (n>.0001),n,np.inf)
    return t,near.argmax(axis=-1)

# Slightly turn the chair away from frontal symmetry.
angle=np.deg2rad(13.)
rot=np.array([[np.cos(angle),0,np.sin(angle)],[0,1,0],[-np.sin(angle),0,np.cos(angle)]],np.float32)
def intersect(o,d,shift,objects=True):
    shape=d.shape[:-1];best=np.full(shape,np.inf,np.float32);mat=np.zeros(shape,np.int8);axis=np.zeros(shape,np.int8)
    for lo,hi,m in ROOM:
        t,a=box_hit(o,d,np.array(lo,np.float32),np.array(hi,np.float32)); take=t<best
        best=np.where(take,t,best);axis=np.where(take,a,axis);mat=np.where(take,m,mat)
    if objects:
        local=(o-shift)@rot
        ld=d@rot
        for lo,hi,m in CHAIR:
            t,a=box_hit(local,ld,np.array(lo,np.float32),np.array(hi,np.float32)); take=t<best
            best=np.where(take,t,best);axis=np.where(take,a,axis);mat=np.where(take,m,mat)
    n=np.eye(3,dtype=np.float32)[axis]*-np.sign(np.take_along_axis(d,axis[...,None],axis=-1))
    chair=(mat==4)|(mat==5)
    cn=(np.eye(3,dtype=np.float32)[axis]*-np.sign(np.take_along_axis(d@rot,axis[...,None],axis=-1)))@rot.T
    n=np.where(chair[...,None],cn,n)
    return best,mat,n

def shadow(p,light,shift):
    d=light-p;dist=np.linalg.norm(d,axis=-1);d/=dist[...,None];local=(p-shift)@rot;d=d@rot
    inv=1/np.where(np.abs(d)<1e-7,np.where(d>=0,1e-7,-1e-7),d)
    ox,oy,oz=local.transpose(2,0,1);ix,iy,iz=inv.transpose(2,0,1)
    hit=np.zeros(dist.shape,bool)
    for lo,hi,_ in CHAIR:
        ax=(lo[0]-ox)*ix;bx=(hi[0]-ox)*ix;ay=(lo[1]-oy)*iy;by=(hi[1]-oy)*iy;az=(lo[2]-oz)*iz;bz=(hi[2]-oz)*iz
        near=np.maximum(np.maximum(np.minimum(ax,bx),np.minimum(ay,by)),np.minimum(az,bz))
        far=np.minimum(np.minimum(np.maximum(ax,bx),np.maximum(ay,by)),np.maximum(az,bz))
        hit|=(far>=np.maximum(near,.0001))&(near>.0001)&(near<dist-.001)
    return ~hit

# Four deterministic offsets for anti-aliasing. Independent textures have the
# same world-coordinate origin in both exposures, and no per-frame random jitter.
def render(direction,w,h,samples=4):
    result=np.zeros((h,w,3),np.float32)
    offsets=[(.25,.25),(.75,.25),(.25,.75),(.75,.75)][:samples]
    for sx,sy in offsets:
      for j in range(0,h,60):
        row=np.arange(j,min(j+60,h),dtype=np.float32)+sy;col=np.arange(w,dtype=np.float32)+sx
        x,y=np.meshgrid((col/w-.5)*1.06,(.5-row/h)*1.06*h/w)
        d=(F+x[...,None]*R+y[...,None]*U).astype(np.float32);d/=np.linalg.norm(d,axis=-1,keepdims=True)
        t=np.broadcast_to(col[None,:]/w,x.shape);t=t if direction==1 else 1-t
        if direction==0:t=np.full_like(t,.28)
        shift=np.stack([position(t),np.zeros_like(t),np.full_like(t,.55)],axis=-1).astype(np.float32)
        dist,mat,n=intersect(CAM,d,shift);p=CAM+d*np.where(np.isfinite(dist),dist,0)[...,None];px,py,pz=p.transpose(2,0,1)
        color=np.zeros_like(p)+[.15,.15,.14]
        # Low contrast plaster variation and fine nonperiodic surface texture.
        micro=(np.sin(px*153.7+py*137.1+pz*97.7)*np.sin(px*99.3-pz*182.2+py*51.1))
        plaster=.975+.018*np.sin(px*2.7+pz*3.2)*np.cos(py*4.2)+.012*np.sin(px*23.1+py*9.1+pz*12.7)+.013*micro
        color=np.where((mat==2)[...,None],np.array([.54,.51,.445])*plaster[...,None],color)
        color=np.where((mat==3)[...,None],np.array([.49,.47,.41])*plaster[...,None],color)
        # Large staggered stone slabs; use shallow joints, not black grid lines.
        tilez=np.mod(pz+.12,.91);tilex=np.mod(px+.12+np.floor((pz+.12)/.91)*.69,1.38)
        joint=np.minimum(np.minimum(tilez,.91-tilez),np.minimum(tilex,1.38-tilex)); joint=np.clip(joint/.012,0,1)
        stone=(.94+.045*np.sin(px*8+pz*6)*np.sin(pz*11-px*3)+.04*micro)*(.78+.22*joint)
        color=np.where((mat==1)[...,None],np.array([.235,.218,.185])*stone[...,None],color)
        lp=(p-shift)@rot;lx=lp[...,0];lz=lp[...,2]
        grain=.88+.09*np.sin(lz*73+np.sin(lx*21+py*3)*1.8)+.025*np.sin(lz*223+lx*39)+.016*micro
        grain2=.9+.07*np.sin(lx*142+np.sin(py*12+lz*14))+.02*micro
        color=np.where((mat==4)[...,None],np.array([.33,.16,.068])*grain[...,None],color)
        color=np.where((mat==5)[...,None],np.array([.26,.12,.052])*grain2[...,None],color)
        color=np.where((mat==6)[...,None],np.array([.37,.33,.26])*plaster[...,None],color)
        # Large off-camera window at left. Multiple samples model broad indirect
        # daylight, with occlusion by the one chair at that pixel's sample time.
        direct=np.zeros_like(x); pp=p+n*.002
        for light in [(-3.9,3.25,-1.4),(-3.9,2.75,-.25),(-3.9,2.65,1.4)]:
            L=np.array(light,np.float32)-p;distl=np.linalg.norm(L,axis=-1);L/=distl[...,None]
            lambert=np.maximum(0,np.sum(n*L,axis=-1)); visible=shadow(pp,np.array(light,np.float32),shift)
            direct+=lambert*visible*(1/(1+.06*distl**2))
        direct/=3
        # Directional late-afternoon sunlight passing through a window beyond
        # the left edge. The reveal is sampled in world coordinates, at the
        # same instant as the visible geometry and its shadow.
        sunlight=np.zeros_like(x)
        for off in [-.018,0.,.018]:
            sv=np.array([-.81,.29+off,-.51+off],np.float32);sv/=np.linalg.norm(sv)
            wl=(-4.59-px)/sv[0];wy=py+wl*sv[1];wz=pz+wl*sv[2]
            aperture=np.minimum(np.minimum(wy-.78,3.05-wy),np.minimum(wz+2.72,1.48-wz))
            aperture=np.clip(aperture/.055,0,1)
            mullion=1-.85*np.clip(1-np.abs(wz+.62)/.045,0,1)
            visible=shadow(pp,pp+sv*18,shift)
            sunlight+=aperture*mullion*visible*np.maximum(0,np.sum(n*sv,axis=-1))
        sunlight/=3
        # Gentle contact shading at wall/floor, and chair feet. No screen-space halos.
        wallgap=np.minimum(np.abs(4.25-pz),np.abs(4.6-np.abs(px)))
        ao=np.where(mat==1,1-.25*np.exp(-wallgap/.18),1-.22*np.exp(-np.maximum(py,0)/.14))
        foot=np.ones_like(x)
        for fx in [-.23,.23]:
          for fz in [-.20,.21]:foot*=1-.25*np.exp(-((lx-fx)**2+(lz-fz)**2)/.012)
        ao*=np.where(mat==1,foot,1)
        lighting=(.16*ao+.74*direct)[...,None]*np.array([.87,.96,1.10])+sunlight[...,None]*np.array([1.32,1.12,.82])
        rgb=color*lighting
        # Slight falloff towards the lens edges. Standard sRGB-ish transfer.
        rgb*=np.clip(1-.22*(x*x+y*y),.6,1)[...,None]
        result[j:j+len(row)]+=np.power(np.clip(rgb,0,1),1/2.2)/len(offsets)
    # A shared deterministic emulsion grain avoids independently changing the walls.
    noise=np.random.default_rng(89173).standard_normal((h,w)).astype(np.float32)*.36
    result+=noise[...,None]*.019
    return np.uint8(np.clip(result*255+.5,0,255))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--width',type=int,default=W);p.add_argument('--samples',type=int,choices=[1,4],default=4);p.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1]/'plates');p.add_argument('--reference',action='store_true');p.add_argument('--plate',choices=['first','second','all'],default='all');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    for name,direction in [('first',1),('second',-1)]+([('reference',0)] if a.reference else []):
      if a.plate!='all' and name!=a.plate:continue
      im=Image.fromarray(render(direction,a.width,round(a.width*H/W),a.samples));im.save(a.output/(name+'.png'),compress_level=7);print(name,im.size,flush=True)
