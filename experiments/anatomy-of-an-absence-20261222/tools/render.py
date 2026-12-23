import argparse, math, os
from pathlib import Path
import numpy as np
from numba import njit, prange, set_num_threads
from PIL import Image
N=145; LO=-2.; STEP=4/(N-1)
P=np.array([[-.91,-.36,1.28],[-.73,-.22,.75],[-.48,-.47,.34],[-.15,-.55,-.13],[.27,-.26,-.57],[.61,.08,-.92],[.88,.46,-1.17]])
Q=np.array([[.54,.69,1.24],[.37,.48,.72],[.14,.29,.36],[.05,.53,-.06],[-.25,.69,-.44],[-.55,.49,-.82],[-.82,.24,-1.23]])
R=np.array([[-1.46,.33,-.04],[-.72,.23,-.05],[-.43,.03,.05],[-.12,-.18,.09],[.25,-.19,.13],[.66,-.1,.03],[1.47,.13,-.20]])
@njit
def sm(a,b,k):
 h=max(k-abs(a-b),0)/k;return min(a,b)-h*h*k*.25
@njit
def cap(x,y,z,a,b,r):
 dx=b[0]-a[0];dy=b[1]-a[1];dz=b[2]-a[2];t=min(1.,max(0.,((x-a[0])*dx+(y-a[1])*dy+(z-a[2])*dz)/(dx*dx+dy*dy+dz*dz)))
 return math.sqrt((x-a[0]-t*dx)**2+(y-a[1]-t*dy)**2+(z-a[2]-t*dz)**2)-r
@njit(parallel=True)
def makefield():
 f=np.empty((N,N,N,2),np.float32)
 for i in prange(N):
  x=LO+i*STEP
  for j in range(N):
   y=LO+j*STEP
   for k in range(N):
    z=LO+k*STEP;xx=x+.13*y+.055*math.sin(3*z+1.2*y);yy=y+.04*math.sin(4*x-2*z);zz=z+.10*math.sin(2*y+1.8*x)
    outer=((abs(xx)/1.27)**3.2+(abs(yy)/.99)**3.2+(abs(zz)/1.02)**3.2)**(1/3.2)-1
    outer=max(outer*.87+.017*math.sin(8*x+3*y)*math.sin(6*z-4*y)+.009*math.sin(19*x+13*z)*math.sin(15*y),-y-.91)
    v=10.
    for a in range(6):
     v=sm(v,cap(x,y,z,P[a],P[a+1],.22+.105*math.sin((a+.55)*math.pi/6)),.11)
     v=sm(v,cap(x,y,z,Q[a],Q[a+1],.17+.14*math.sin((a+.5)*math.pi/6)),.10)
     v=sm(v,cap(x,y,z,R[a],R[a+1],.115+.055*math.sin((a+.5)*math.pi/6)),.075)
    e=(math.sqrt(((x+.59)/.35)**2+((y+.09)/.47)**2+((z+.46)/.26)**2)-1)*.26
    v=sm(v,e,.13)+.009*math.sin(17*x-8*y)*math.sin(14*z+6*y)
    f[i,j,k,0]=max(outer,-v)
    f[i,j,k,1]=max(outer,v)
 return f
@njit
def field(f,x,y,z,m):
 a=(x-LO)/STEP;b=(y-LO)/STEP;c=(z-LO)/STEP
 if a<0 or b<0 or c<0 or a>=N-1 or b>=N-1 or c>=N-1:return .4
 i=int(a);j=int(b);k=int(c);a-=i;b-=j;c-=k
 return (1-a)*((1-b)*((1-c)*f[i,j,k,m]+c*f[i,j,k+1,m])+b*((1-c)*f[i,j+1,k,m]+c*f[i,j+1,k+1,m]))+a*((1-b)*((1-c)*f[i+1,j,k,m]+c*f[i+1,j,k+1,m])+b*((1-c)*f[i+1,j+1,k,m]+c*f[i+1,j+1,k+1,m]))
@njit
def scene(f,x,y,z,cut):return min(max(field(f,x,y,z,0),z-cut),max(field(f,x,y,z,1),cut-z))
@njit
def shadow(f,x,y,z,cut):
 t=.042;s=1.
 for _ in range(35):
  d=scene(f,x-.53*t,y+.75*t,z+.39*t,cut)
  if d<.003:return .10
  s=min(s,13*d/t);t+=max(.018,min(.24,d*.8))
  if t>3.5:break
 return max(.10,s)
@njit
def pixel(f,ox,oy,oz,dx,dy,dz,cut):
 t=0.;hit=False
 for _ in range(145):
  x=ox+dx*t;y=oy+dy*t;z=oz+dz*t
  if t>8 or y<-.935:break
  d=scene(f,x,y,z,cut)
  if d<.0035:hit=True;break
  t+=max(.005,min(.3,d*.75))
 if not hit:
  t=(-.935-oy)/dy
  if t>0:
   x=ox+t*dx;z=oz+t*dz;rr=x*x+z*z;ss=shadow(f,x,-.929,z,cut) if rr<8 else 1.;g=math.exp(-rr*.25)*ss
   return 28+13*g,29+12*g,28+10*g
  return 26.,27.,26.
 e=.009;nx=scene(f,x+e,y,z,cut)-scene(f,x-e,y,z,cut);ny=scene(f,x,y+e,z,cut)-scene(f,x,y-e,z,cut);nz=scene(f,x,y,z+e,cut)-scene(f,x,y,z-e,cut);l=max(.000001,math.sqrt(nx*nx+ny*ny+nz*nz));nx/=l;ny/=l;nz/=l
 direct=max(0.,-.53*nx+.75*ny+.39*nz);sh=shadow(f,x+.017*nx,y+.017*ny,z+.017*nz,cut);ao=0.
 for h in (.035,.09,.18,.32):ao+=max(0.,h-scene(f,x+nx*h,y+ny*h,z+nz*h,cut))/h
 ao=max(.23,1.-ao*.21);rim=max(0.,nx*.68+ny*.12-nz*.72);light=(.34+.88*direct*sh+.13*rim)*ao
 grain=.55*math.sin(173*x+41*y+113*z+2.1*math.sin(67*y+83*z))+.45*math.sin(139*y-97*z+121*x+2.6*math.sin(61*x-77*y))+.35*math.sin(303*z+221*x+51*y)+.4*math.sin(49*x+8*math.sin(37*z)+61*y+39*z)
 if z>cut+.006 and field(f,x,y,z,1)<.02:
  p=math.sin(7*x+3*y+2*z)*math.sin(6*z-3*y);br=157+8*p+3*grain;bg=175+8*p+3*grain;bb=170+8*p+3*grain
 elif z>cut-.013 and nz>.8:
  s=math.sin(22*y+3*math.sin(2*x+z)+.8*math.sin(7*z+4*x));br=206+12*s+5*grain;bg=132+8*s+3*grain;bb=89+5*s+2*grain
 else:
  p=math.sin(5*x+3*y+2*z)*math.sin(4*z-3*y)+.4*math.sin(9*y+7*x);br=164+18*p+7*grain;bg=90+12*p+4*grain;bb=59+8*p+3*grain
 return min(255.,br*light+5),min(255.,bg*light+4),min(255.,bb*light+4)
@njit(parallel=True)
def render(f,cut,w,h):
 im=np.empty((h,w,3),np.uint8);d=np.array([-.32,-.28,-.905]);d=d/np.sqrt((d*d).sum());r=np.array([-d[2],0.,d[0]]);r=r/np.sqrt((r*r).sum());up=np.cross(r,d);up=up/np.sqrt((up*up).sum())
 for j in prange(h):
  for i in range(w):
   u=(i+.5-w/2)/h*3.25;v=(h/2-j-.5)/h*3.25;o=-d*4.8+r*u+up*(v-.04);a,b,c=pixel(f,o[0],o[1],o[2],d[0],d[1],d[2],cut);im[j,i,0]=a;im[j,i,1]=b;im[j,i,2]=c
 return im
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--frames',type=int,default=61);p.add_argument('--size',type=int,default=640);p.add_argument('--preview',action='store_true');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True);set_num_threads(min(8,os.cpu_count() or 1));f=makefield()
 cuts=[1.18,.6,.12,-.38,-.86] if a.preview else np.linspace(1.24,-1.24,a.frames)
 for i,c in enumerate(cuts):
  Image.fromarray(render(f,float(c),a.size,a.size)).save(a.output/f'{i:03d}.jpg',quality=91,subsampling=0,optimize=True);print(i,round(float(c),4),flush=True)
