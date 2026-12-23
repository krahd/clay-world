"""Original procedural architectural plates. No external source imagery."""
import numpy as np
from PIL import Image
from pathlib import Path
import math, sys
W,H=840,560
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'assets'
OUT.mkdir(parents=True,exist_ok=True)
# world axes: x across room, y into room, z up. All units are metres.
def norm(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def rot(a):
 c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]],dtype=np.float32)
class Scene:
 def __init__(self,angle):
  self.boxes=[]; self.cyls=[]; self.angle=angle
  self.add((-1.2,-2.4,-.15),(5.2,5.7,0),'floor')
  self.add((-.15,-2.4,0),(0,5.6,3.15),'plaster')
  self.add((4.4,-2.4,0),(4.55,5.6,3.15),'plaster')
  self.add((0,5.5,0),(1.9,5.65,3.15),'plaster')
  self.add((3.75,5.5,0),(4.4,5.65,3.15),'plaster')
  self.add((1.9,5.5,0),(3.75,5.65,1.12),'plaster')
  self.add((1.9,5.5,2.62),(3.75,5.65,3.15),'plaster')
  self.add((0,-.12,0),(.78,.04,3.15),'plaster')
  self.add((1.82,-.12,0),(4.4,.04,3.15),'plaster')
  self.add((.78,-.12,2.13),(1.82,.04,3.15),'plaster')
  self.add((0,-2.4,3.10),(4.4,5.7,3.25),'plaster')
  # sill, window frame and mullions; open unglazed luminous sky
  self.add((1.82,5.29,1.09),(3.82,5.7,1.14),'sill')
  for x in [1.91,2.80,3.69]: self.add((x,5.52,1.14),(x+.045,5.60,2.63),'wood')
  for z in [1.14,1.87,2.57]: self.add((1.91,5.52,z),(3.73,5.60,z+.045),'wood')
  # baseboards and door casing
  for a,b in [((0,.05,0),(.024,5.5,.11)),((4.376,.05,0),(4.4,5.5,.11)),((0,5.475,0),(4.4,5.5,.11)),((0,.04,0),(.78,.066,.11)),((1.82,.04,0),(4.4,.066,.11))]: self.add(a,b,'base')
  for a,b in [((.72,-.17,0),(.79,.075,2.21)),((1.81,-.17,0),(1.88,.075,2.21)),((.72,-.17,2.13),(1.88,.075,2.21))]: self.add(a,b,'wood')
  # the door, its recessed panels, hardware and key are in common rotated local coordinates
  o=np.array([.80,.018,0]); R=rot(angle)
  def door(a,b,m): self.add(a,b,m,o,R)
  door((0,-.026,.015),(1.00,.035,2.115),'wood')
  for z0,z1 in [(.18,.89),(1.24,1.94)]:
   for a,b in [((.13,.035,z0),(.87,.058,z0+.045)),((.13,.035,z1-.045),(.87,.058,z1)),((.13,.035,z0),(.175,.058,z1)),((.825,.035,z0),(.87,.058,z1))]: door(a,b,'trim')
   door((.18,.035,z0+.05),(.82,.038,z1-.05),'panel')
  door((.812,.037,.92),(.925,.049,1.20),'metal')
  door((.812,-.038,.92),(.925,-.026,1.20),'metal')
  def cyl(a,b,r,m): self.cylinder(o+R@np.array(a),o+R@np.array(b),r,m)
  cyl((.87,.045,1.125),(.87,.106,1.125),.025,'metal')
  cyl((.87,.106,1.125),(.75,.106,1.125),.019,'metal')
  cyl((.87,-.035,1.125),(.87,-.09,1.125),.025,'metal')
  cyl((.87,-.09,1.125),(.75,-.09,1.125),.019,'metal')
  # key: stem and visibly open oval bow in the local x-z plane, not a disk
  cyl((.87,.052,1.008),(.87,.143,1.008),.008,'key')
  pts=[(.87+.026*np.cos(t),.155,1.008+.036*np.sin(t)) for t in np.linspace(0,2*np.pi,19)]
  for a,b in zip(pts,pts[1:]): cyl(a,b,.006,'key')
  cyl((.87,.143,1.008),(.87,.155,1.008),.009,'key')
  # Small orphaned fastener and a washer near the old table footprint.
  self.cylinder(np.array([2.26,3.28,.006]),np.array([2.303,3.306,.006]),.004,'key')
  self.cylinder(np.array([2.26,3.28,.006]),np.array([2.265,3.283,.006]),.010,'metal')
 def add(self,a,b,m,o=None,R=None):
  self.boxes.append((np.array(a,dtype=np.float32),np.array(b,dtype=np.float32),m,np.zeros(3,dtype=np.float32) if o is None else np.asarray(o,dtype=np.float32),np.eye(3,dtype=np.float32) if R is None else R))
 def cylinder(self,a,b,r,m): self.cyls.append((np.asarray(a,dtype=np.float32),np.asarray(b,dtype=np.float32),r,m))
 def trace(self,O,D,shadow=False):
  n=len(D); best=np.full(n,1e5,dtype=np.float32); ids=np.full(n,-1,dtype=np.int16); normal=np.zeros_like(D)
  for i,(a,b,m,o,R) in enumerate(self.boxes):
   oo=(O-o)@R; dd=D@R
   safe=np.where(np.abs(dd)<1e-8, np.where(dd>=0,1e-8,-1e-8),dd)
   ta=(a-oo)/safe;tb=(b-oo)/safe
   near=np.minimum(ta,tb);far=np.maximum(ta,tb); lo=near.max(axis=1); hi=far.min(axis=1)
   t=np.where(lo>1e-4,lo,hi); mask=(hi>=np.maximum(lo,1e-4))&(t<best)&(t>1e-4)
   if not np.any(mask):continue
   best[mask]=t[mask];ids[mask]=i
   if not shadow:
    ax=np.where((lo>1e-4),near.argmax(axis=1),far.argmin(axis=1))[mask]; v=np.zeros((len(ax),3),dtype=np.float32); v[np.arange(len(ax)),ax]=np.where(lo[mask]>1e-4,-1,1)*np.sign(dd[mask,ax]);normal[mask]=v@R.T
  # Finite cylinder sides and caps. Restrict to visible object proximity via intersection.
  for j,(a,b,r,m) in enumerate([] if shadow else self.cyls):
   ba=b-a; L=float(np.linalg.norm(ba)); u=ba/L; oc=O-a
   dv=np.sum(D*u,axis=1); ov=np.sum(oc*u,axis=-1); q=D-dv[:,None]*u; p=oc-np.asarray(ov)[...,None]*u
   A=np.sum(q*q,axis=1); B=np.sum(q*p,axis=1); C=np.sum(p*p,axis=-1)-r*r; disc=B*B-A*C
   t=(-B-np.sqrt(np.maximum(disc,0)))/np.maximum(A,1e-9); h=ov+t*dv
   mask=(disc>=0)&(t>1e-4)&(t<best)&(h>=0)&(h<=L)
   if np.any(mask):
    best[mask]=t[mask];ids[mask]=len(self.boxes)+j
    if not shadow: normal[mask]=norm((O+D*t[:,None]-a-h[:,None]*u)[mask])
  return best,ids,normal
 def render(self,eye,target,fov,seed):
  eye=np.array(eye,dtype=np.float32); target=np.array(target,dtype=np.float32)
  fw=norm(target-eye); rt=norm(np.cross(fw,[0,0,1])).astype(np.float32); up=np.cross(rt,fw).astype(np.float32)
  xx,yy=np.meshgrid((np.arange(W,dtype=np.float32)+.5-W/2)/(H/2),-(np.arange(H,dtype=np.float32)+.5-H/2)/(H/2)); scale=math.tan(math.radians(fov)/2)
  D=norm(fw+scale*(xx.ravel()[:,None]*rt+yy.ravel()[:,None]*up)).astype(np.float32)
  ts,ids,N=self.trace(eye,D); P=eye+D*np.minimum(ts,100)[:,None]; hit=ids>=0
  rgb=np.zeros((len(D),3),np.float32); rgb[:]=[.88,.85,.77]; rng=np.random.default_rng(seed)
  # coherent low and high spatial frequencies, not independent pixel speckle alone
  x,y,z=P.T
  rough=(np.sin(x*17+y*19+z*8)*np.sin(y*33-z*21+x*12)+.5*np.sin(x*67-y*57+z*33)*np.cos(z*73+x*18))/1.5
  mott=(np.sin(x*3.3+y*4.1+z*2.3)*np.cos(z*5.1-y*2.4)+.45*np.cos(x*12.7+y*9.3+z*8.1))/1.45
  matnames=[b[2] for b in self.boxes]+[c[3] for c in self.cyls]
  palette={'plaster':(.73,.70,.63),'floor':(.58,.55,.48),'wood':(.48,.35,.25),'panel':(.43,.31,.22),'trim':(.50,.38,.28),'base':(.42,.35,.27),'sill':(.75,.70,.59),'metal':(.36,.30,.22),'key':(.57,.46,.30)}
  alb=rgb.copy()
  for i,m in enumerate(matnames):
   mask=ids==i
   if not np.any(mask):continue
   val=np.tile(np.array(palette[m],dtype=np.float32),(mask.sum(),1)); r=rough[mask]; k=mott[mask]
   if m=='plaster':
    stain=np.exp(-z[mask]*5)*(.13+.04*np.sin(x[mask]*8+y[mask]*7)); val*= (1+.11*k+.07*r-stain)[:,None]
   elif m=='floor':
    X=x[mask];Y=y[mask]; fracx=np.mod(X+.015,.305);fracy=np.mod(Y+.018,.305); grout=(np.minimum(fracx,.305-fracx)<.004)|(np.minimum(fracy,.305-fracy)<.004)
    # earlier table protected rectangular patch, with worn edges rather than graphic outline
    patch=(1/(1+np.exp(np.clip((np.abs(X-2.65)-.82)*65,-60,60))))*(1/(1+np.exp(np.clip((np.abs(Y-3.6)-.66)*65,-60,60))))
    tile=.06*np.sin(np.floor(X/.305)*27.31+np.floor(Y/.305)*18.17)
    val*= (1+.14*patch+.10*k+.075*r+tile-.25*grout)[:,None]
   elif m in ('wood','panel','trim','base'):
    a,b,_,o,R=self.boxes[i]; L=(P[mask]-o)@R; grain=np.sin(120*L[:,0]+1.1*np.sin(L[:,2]*13)+.5*np.sin(L[:,2]*45)); val*= (1+.05*grain+.09*k+.05*r)[:,None]
   else: val*= (1+.12*r)[:,None]
   alb[mask]=val
  # Window daylight. Trace occlusion to two samples on window aperture. Physically motivated but intentionally stylised.
  ix=np.flatnonzero(hit); PP=P[ix]+N[ix]*.002; NN=N[ix]; illum=np.full(len(ix),.19,np.float32)
  illum+=.075*np.maximum(NN[:,2],0)+.07*np.maximum(NN[:,1],0)
  for light in [(2.15,5.49,2.34),(3.45,5.49,1.45)]:
   v=np.array(light,dtype=np.float32)-PP; dist=np.linalg.norm(v,axis=1); L=v/np.maximum(dist[:,None],1e-5); cosine=np.maximum((NN*L).sum(axis=1),0); use=np.flatnonzero(cosine>.003)
   if len(use):
    sh,_,_=self.trace(PP[use],L[use],shadow=True); vis=sh>=dist[use]-.018
    illum[use]+=.78*cosine[use]*vis/(1+.11*dist[use]**2)
  # faint light from the stairwell, non-literal ambient contribution
  v=np.array([1.5,-1.8,2.8],dtype=np.float32)-PP; dist=np.linalg.norm(v,axis=1); L=v/np.maximum(dist[:,None],1e-5); cosine=np.maximum((NN*L).sum(axis=1),0); use=np.flatnonzero(cosine>.003)
  if len(use):
   sh,_,_=self.trace(PP[use],L[use],shadow=True); illum[use]+=.25*cosine[use]*(sh>=dist[use]-.02)/(1+.15*dist[use]**2)
  rgb[ix]=alb[ix]*illum[:,None]
  # photographic tonal curve, subtle sepia; retain deep shadows and warm highlights
  lum=rgb@np.array([.26,.59,.15],dtype=np.float32); lum=np.clip((lum*1.57)**.65,0,1)
  # a controlled vignette and fine grain simulate a printed plate
  vign=np.clip(1-.09*(xx.ravel()**2+yy.ravel()**2),.75,1); lum=np.clip(lum*vign+rng.normal(0,.009,len(lum)),0,1)
  tone=np.stack([lum*1.025+.017,lum*.997+.012,lum*.94+.011],axis=1)
  return Image.fromarray(np.uint8(np.clip(tone.reshape(H,W,3),0,1)*255),'RGB')

plates=[('01-doorway',1.13,(1.30,-1.13,1.54),(2.29,3.5,1.19),56),('02-floor',1.13,(2.62,2.00,1.85),(2.65,3.55,0),49),('03-key',1.13,None,None,38),('04-landing',.23,(2.00,-1.37,1.58),(1.04,.08,1.02),51)]
for i,(name,angle,eye,target,fov) in enumerate(plates):
 if len(sys.argv)>2 and name not in sys.argv[2:]: continue
 if eye is None:
  R=rot(angle); o=np.array([.80,.018,0]); eye=o+R@np.array([.64,1.03,1.23]); target=o+R@np.array([.865,.13,1.055]);
 print('render',name,flush=True); Scene(angle).render(eye,target,fov,421+i).save(OUT/(name+'.jpg'),quality=91,subsampling=0,optimize=True)
