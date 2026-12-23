from pathlib import Path
import math,sys
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image, ImageDraw
from numba import njit,prange
ROOT=Path(__file__).resolve().parents[1]
# Profiles are invented, not traced from photographs. Coordinates in millimetre-like model units.
# Each profile has independently drawn forehead, nose, mouth, chin, neck and shoulder.
A=[(-.60,.05),(-.77,.30),(-.65,.55),(-.43,.72),(-.40,1.06),(-.66,1.33),(-.78,1.73),(-.75,2.02),(-.58,2.31),(-.31,2.49),(.04,2.54),(.38,2.45),(.56,2.27),(.59,2.06),(.55,1.95),(.65,1.82),(.84,1.68),(.83,1.61),(.62,1.57),(.59,1.47),(.65,1.42),(.55,1.37),(.58,1.29),(.47,1.16),(.30,1.13),(.21,.92),(.26,.70),(.66,.49),(.79,.29),(.74,.05)]
B=[(-.70,.05),(-.78,.26),(-.60,.48),(-.24,.67),(-.17,.90),(-.25,1.09),(-.46,1.15),(-.56,1.29),(-.52,1.37),(-.64,1.44),(-.61,1.50),(-.51,1.55),(-.73,1.61),(-.78,1.70),(-.59,1.85),(-.52,1.99),(-.55,2.15),(-.43,2.35),(-.18,2.52),(.10,2.54),(.43,2.47),(.66,2.23),(.74,1.92),(.69,1.62),(.52,1.34),(.38,1.10),(.40,.77),(.64,.54),(.77,.31),(.64,.05)]
STEP=.0125; X0=-1.40; Y0=-.2; NX=225; NY=241

def profile(poly):
 im=Image.new('L',(NX,NY));d=ImageDraw.Draw(im);d.polygon([((x-X0)/STEP,(y-Y0)/STEP) for x,y in poly],fill=255)
 m=np.asarray(im)>0; s=(distance_transform_edt(~m)-distance_transform_edt(m))*STEP
 return gaussian_filter(s,1.9).astype(np.float32)

@njit(cache=True)
def interp(a,x,y):
 u=(x-X0)/STEP;v=(y-Y0)/STEP
 if u<0 or u>=NX-1 or v<0 or v>=NY-1: return max(abs(x)-.95,max(-y,y-2.61),.05)
 i=int(u);j=int(v);f=u-i;g=v-j
 return (a[j,i]*(1-f)+a[j,i+1]*f)*(1-g)+(a[j+1,i]*(1-f)+a[j+1,i+1]*f)*g
@njit(cache=True)
def field(a,b,x,y,z,c,s):
 u=c*x-s*z;v=s*x+c*z
 d1=interp(a,u,y);d2=interp(b,v,y)
 # Rounded intersection of two extruded silhouettes, rather than a rectangular voxel grid.
 k=.045
 h=max(k-abs(d1-d2),0.)/k
 d=max(d1,d2)+h*h*k*.25
 cut=(u-v)*.7071+.12*math.sin(2.5*y+1.1)+.038*math.sin(7*y+2*(u+v))
 # Three irregular curved slots retain material bridges at top and base.
 slot=max(min(.052-abs(cut+.48),y-.91,2.32-y),min(.048-abs(cut-.015),y-.57,2.25-y),min(.061-abs(cut-.47),y-1.02,2.10-y))
 d=max(d,slot)
 return d+.0013*math.sin(29*u+5*y)*math.sin(25*v-9*y)*math.sin(37*y+3*u)
@njit(cache=True)
def trace(a,b,ox,oy,oz,dx,dy,dz,c,s,limit):
 t=0.
 for i in range(105):
  x=ox+t*dx;y=oy+t*dy;z=oz+t*dz
  d=field(a,b,x,y,z,c,s)
  if d<.0024:return t
  t+=max(.004,d*.72)
  if t>limit:return -1.
 return -1.
@njit(cache=True,parallel=True)
def projection(a,b,c,s,axis):
 # The same volume is sampled by parallel rays onto the two walls.
 arr=np.zeros((NY,NX),np.float32)
 for j in prange(NY):
  y=Y0+j*STEP
  for i in range(NX):
   u=X0+i*STEP
   if axis==0:t=trace(a,b,1.5,y,u,-1.,0.,0.,c,s,3.)
   else:t=trace(a,b,u,y,1.5,0.,0.,-1.,c,s,3.)
   if t>=0:arr[j,i]=1.
 return arr
@njit(cache=True)
def shadow(m,x,y):
 u=(x-X0)/STEP;v=(y-Y0)/STEP
 if u<0 or u>=NX-1 or v<0 or v>=NY-1:return 0.
 i=int(u);j=int(v);f=u-i;g=v-j
 return (m[j,i]*(1-f)+m[j,i+1]*f)*(1-g)+(m[j+1,i]*(1-f)+m[j+1,i+1]*f)*g
@njit(cache=True,parallel=True)
def render(a,b,sa,sb,c,s,W,H):
 out=np.empty((H,W,3),np.uint8)
 # orthographic viewing of an actual corner. No composited portrait images.
 ex,ey,ez=4.5,3.0,5.5;cx,cy,cz=-.25,1.35,-.25
 dx,dy,dz=cx-ex,cy-ey,cz-ez;n=math.sqrt(dx*dx+dy*dy+dz*dz);dx/=n;dy/=n;dz/=n
 rx,rz=-dz,dx;n=math.sqrt(rx*rx+rz*rz);rx/=n;rz/=n
 ux,uy,uz=-dy*rz,dz*rx-dx*rz,dy*rx
 # up vector orientation
 if uy<0:ux=-ux;uy=-uy;uz=-uz
 scale=7.25/W
 for j in prange(H):
  for i in range(W):
   u=(i-W*.5)*scale;v=(H*.5-j)*scale
   ox=ex+u*rx+v*ux;oy=ey+v*uy;oz=ez+u*rz+v*uz
   tx=(-2.38-ox)/dx;tz=(-2.38-oz)/dz;ty=(.055-oy)/dy
   t=min(tx,tz,ty)
   hit=trace(a,b,ox,oy,oz,dx,dy,dz,c,s,t)
   if hit>=0:
    x=ox+dx*hit;y=oy+dy*hit;z=oz+dz*hit
    e=.005
    nx=field(a,b,x+e,y,z,c,s)-field(a,b,x-e,y,z,c,s);ny=field(a,b,x,y+e,z,c,s)-field(a,b,x,y-e,z,c,s);nz=field(a,b,x,y,z+e,c,s)-field(a,b,x,y,z-e,c,s)
    norm=math.sqrt(nx*nx+ny*ny+nz*nz)+1e-8;nx/=norm;ny/=norm;nz/=norm
    # rough stoneware, diffuse directional key and a cool fill
    key=max(0.,.36*nx+.84*ny+.40*nz);fill=max(0.,-.78*nx+.28*ny+.55*nz)
    occ=1.
    for rr in (.025,.065,.14):occ-=max(0.,rr-field(a,b,x+nx*rr,y+ny*rr,z+nz*rr,c,s))*.9
    light=(.26+.78*key+.25*fill)*max(.5,occ)
    q=.93+.047*math.sin(9*y+3*math.sin(7*x))*math.cos(8*z)+.014*math.sin(127*x+109*y+87*z)
    R=151*light*q;G=79*light*q;B=51*light*q
   else:
    x=ox+dx*t;y=oy+dy*t;z=oz+dz*t
    grain=1.+.009*math.sin(189*x+173*y+211*z)*math.sin(97*x-127*y+79*z)
    if t==tx:
     sh=shadow(sa,z,y);illum=(.90+.09*math.exp(-.6*((y-1.5)**2+z*z)))*(1-.72*sh)
     R=200*illum*grain;G=192*illum*grain;B=174*illum*grain
    elif t==tz:
     sh=shadow(sb,x,y);illum=(.85+.11*math.exp(-.65*((y-1.5)**2+x*x)))*(1-.73*sh)
     R=216*illum*grain;G=203*illum*grain;B=181*illum*grain
    else:
     # contact shadow and corner occlusion
     r=math.sqrt(x*x+z*z);occ=.20*math.exp(-2.6*r*r)+.17*math.exp(-4.5*max(0.,x+2.38))+.17*math.exp(-4.5*max(0.,z+2.38))
     illum=(.85-occ)*grain;R=182*illum;G=168*illum;B=146*illum
   # restrained optical falloff and film-like grain
   vig=1-.10*((i-W*.5)/(W*.5))**2-.065*((j-H*.5)/(H*.5))**2
   noise=(((i*73856093)^(j*19349663))%101-50)*.018
   out[j,i,0]=min(255,max(0,R*vig+noise));out[j,i,1]=min(255,max(0,G*vig+noise));out[j,i,2]=min(255,max(0,B*vig+noise))
 return out

def tilt(poly,theta):
 out=[]
 for x,y in poly:
  t=theta*min(1,max(0,(y-.72)/.48))
  out.append((x*math.cos(t)-(y-1.05)*math.sin(t),1.05+x*math.sin(t)+(y-1.05)*math.cos(t)))
 top=max(y for x,y in out)
 return [(x,.05+(y-.05)*2.49/(top-.05)) for x,y in out]

def fields():
 return profile(tilt([(-x,y) for x,y in A],.11)),profile(tilt(B,-.18))

def main():
 a,b=fields()
 for index in map(int,sys.argv[1:] or range(180)):
  ang=2*math.pi*index/180;c=math.cos(ang);s=math.sin(ang)
  sa=gaussian_filter(projection(a,b,c,s,0),1.1);sb=gaussian_filter(projection(a,b,c,s,1),1.1)
  img=Image.fromarray(render(a,b,sa,sb,c,s,1000,660))
  img.save(ROOT/'frames'/f'{index:03}.jpg',quality=91,subsampling=0,optimize=True)
  print(index,flush=True)
if __name__=='__main__':main()
