import argparse, math, os
from pathlib import Path
import numpy as np
from numba import njit, prange
from PIL import Image

# A single continuous negative volume, cut through a clay monolith.
# Coordinates: x across, y up, z along the passage. Positive field is air.
@njit(inline='always')
def path(z):
    return 1.70*math.sin(.26*z)+.30*math.sin(.49*z+.8)
@njit(inline='always')
def dims(z):
    # Sequence of constrictions and broad, asymmetric chambers.
    a=math.exp(-((z+6.0)/2.0)**2); b=math.exp(-((z-.5)/2.5)**2); c=math.exp(-((z-7)/2.0)**2)
    w=.83+1.65*a+1.90*b+1.70*c
    h=1.48+1.75*a+2.45*b+1.45*c
    return w,h
@njit(inline='always')
def box(x,y,z,rx,ry,rz):
    qx=abs(x)-rx; qy=abs(y)-ry; qz=abs(z)-rz
    return math.sqrt(max(qx,0.)**2+max(qy,0.)**2+max(qz,0.)**2)+min(max(qx,max(qy,qz)),0.)
@njit(inline='always')
def outerfield(x,y,z):
    slab=box(x+.15,y-.90,z,5.1,3.28,11.8)-.08
    # The upper surface leans down on one side and varies along the passage.
    crown=(y-(3.5+.30*x+.055*z))*.94
    shoulder=(abs(x+.15)+.20*(y+.65)-5.34)*.96
    return max(slab,crown,shoulder)
@njit(inline='always')
def rawscene(x,y,z):
    # Slightly rounded slab, with a carved, asymmetric, noncircular vault.
    outer=outerfield(x,y,z)
    w,h=dims(z)
    cy=-1.63+h*.83
    yy=(y-cy)/h
    xx=(x-path(z)-.78*yy*math.sin(.45*z+.6))/w
    # A pointed upper arch and wide flattened lower edge, not a tube.
    # Unequal, faceted roof planes above broad vertical walls.
    r=max(abs(xx)+.26*yy, .80*abs(xx)+.65*yy, -yy, yy+.36*xx)
    tunnel=(1-r)*min(w,h)*.48
    # Floor plane inside, slightly undulating. The view stands above it.
    tunnel=min(tunnel,(y+1.92-.10*math.sin(z*.7))*.8)
    # Subtle undulation in the clay wall itself.
    tunnel+=.004*math.sin(x*9+y*5+z*2)*math.sin(y*7-z*4)+.012*math.sin(x*3+y*2-z*1.7)
    # Three diagonal sky cuts, each connected to the main passage.
    slit=-100.
    for i in range(3):
        zz=-6.5+6.5*i
        dx=x-path(zz)
        dz=z-zz
        angle=(-.47 if i==1 else .36)+.10*i
        u=dx*math.cos(angle)+dz*math.sin(angle)
        v=-dx*math.sin(angle)+dz*math.cos(angle)
        # tapered aperture; vertical shear makes different walls catch daylight
        v+=.17*(y-2.0)*(1 if i!=1 else -1)
        width=.26+.08*i+.05*math.sin(u*1.7+i)
        s=-box(u,y-3.7,v,2.0+.2*i,3.45,width)
        slit=max(slit,s*.72)
    air=max(outer,max(tunnel,slit))
    # ground outside and passage floor inside are continuous clay
    return air
# The field is sampled once for all images. Trilinear interpolation is used
# consistently for tracing, visibility and normals.
STEP=.06
X0=-6.3;Y0=-2.52;Z0=-12.6
@njit(parallel=True,fastmath=True)
def field():
    g=np.empty((421,122,211),np.float32)
    for iz in prange(g.shape[0]):
        for iy in range(g.shape[1]):
            for ix in range(g.shape[2]):
                g[iz,iy,ix]=rawscene(X0+ix*STEP,Y0+iy*STEP,Z0+iz*STEP)
    return g
@njit(inline='always',fastmath=True)
def scene(g,x,y,z):
    fx=(x-X0)/STEP;fy=(y-Y0)/STEP;fz=(z-Z0)/STEP
    ix=int(math.floor(fx));iy=int(math.floor(fy));iz=int(math.floor(fz))
    if ix<0 or iy<0 or iz<0 or ix>=210 or iy>=121 or iz>=420:
        return outerfield(x,y,z)
    u=fx-ix;v=fy-iy;w=fz-iz
    a=(1-u)*g[iz,iy,ix]+u*g[iz,iy,ix+1];b=(1-u)*g[iz,iy+1,ix]+u*g[iz,iy+1,ix+1]
    c=(1-u)*g[iz+1,iy,ix]+u*g[iz+1,iy,ix+1];d=(1-u)*g[iz+1,iy+1,ix]+u*g[iz+1,iy+1,ix+1]
    return (1-w)*((1-v)*a+v*b)+w*((1-v)*c+v*d)
@njit(inline='always')
def norm(g,x,y,z):
    e=.065
    nx=scene(g,x+e,y,z)-scene(g,x-e,y,z); ny=scene(g,x,y+e,z)-scene(g,x,y-e,z); nz=scene(g,x,y,z+e)-scene(g,x,y,z-e)
    l=math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9
    return nx/l,ny/l,nz/l
@njit(inline='always')
def shadow(g,x,y,z,dx,dy,dz):
    t=.03; s=1.
    for i in range(32):
        d=scene(g,x+dx*t,y+dy*t,z+dz*t)
        if d<.006: return 0.
        s=min(s,12*d/t)
        t+=max(.025,min(d*.82,1.2))
        if t>20: break
    return max(0.,min(1.,s))
@njit(inline='always')
def hash3(x,y,z):
    t=math.sin(x*127.1+y*311.7+z*74.7)*43758.5453123
    return t-math.floor(t)
@njit(inline='always')
def noise(x,y,z):
    ix=math.floor(x);iy=math.floor(y);iz=math.floor(z)
    fx=x-ix;fy=y-iy;fz=z-iz
    fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz)
    a=0.
    for i in range(2):
        for j in range(2):
            for k in range(2):
                a+=hash3(ix+i,iy+j,iz+k)*(fx if i else 1-fx)*(fy if j else 1-fy)*(fz if k else 1-fz)
    return a
@njit(inline='always')
def ray(g,ox,oy,oz,dx,dy,dz):
    t=.02
    ground=(-2.43-oy)/dy if dy<-.0001 else 100000.
    hit=False
    for i in range(170):
        if t>=ground or t>45: break
        x=ox+dx*t;y=oy+dy*t;z=oz+dz*t
        d=scene(g,x,y,z)
        if d<.012:
            hit=True
            break
        t+=max(.012,min(d*.86,2.8))
    if not hit:
        if ground<100000.:
            t=ground;x=ox+dx*t;y=-2.43;z=oz+dz*t
            nx=0.;ny=1.;nz=0.
        else:
            v=max(0.,dy)
            return .79-.15*v,.78-.14*v,.73-.11*v
    else:
        nx,ny,nz=norm(g,x,y,z)
    # Grain and tool marks are in object space, never screen space.
    coarse=noise(x*1.4,y*1.4,z*1.4); fine=noise(x*65,y*65,z*65) if t<35 else .5
    strata=math.sin(16*(y+.035*math.sin(z*1.7)+.06*coarse)+.6*math.sin(x*2+z*.4))
    # Warm clay, subdued variations in iron-rich deposits.
    pigment=.86+.21*(coarse-.5)+.065*(fine-.5)+.025*strata
    if not hit: pigment*=.65
    # Mottled iron oxide: a cooler, smoke-fired area near one aperture.
    fired=.5+.5*math.sin(.55*z+.6*math.sin(y*1.4)+x*.21)
    baseR=(.73-.15*fired)*pigment; baseG=(.35-.11*fired)*pigment; baseB=(.19-.055*fired)*pigment
    # Directional sunlight with real occlusion through apertures.
    lx=.29;ly=.91;lz=-.295
    nd=max(0.,nx*lx+ny*ly+nz*lz)
    sh=shadow(g,x+nx*.02,y+ny*.02,z+nz*.02,lx,ly,lz) if nd>.001 else 0.
    direct=nd*sh
    # Broad illumination from slits and open ends; approximate diffuse bounce.
    glow=0.
    for i in range(5):
        zz=-13.2 if i==0 else (13.2 if i==4 else -6.5+(i-1)*6.5)
        sy=.15 if i==0 or i==4 else 3.7
        sx=path(zz)
        vx=sx-x;vy=sy-y;vz=zz-z
        dist=math.sqrt(vx*vx+vy*vy+vz*vz)+.0001
        lam=max(0.,(vx*nx+vy*ny+vz*nz)/dist)
        glow+=((2.5 if i==0 or i==4 else 1.7)*(.22+.78*lam))/(1+.40*dist*dist)
    occ=0.
    for j in range(1,5):
        a=.11*j; occ+=max(0.,a-scene(g,x+nx*a,y+ny*a,z+nz*a))*.25/j
    ao=max(.35,1-2.4*occ)
    light=(.032+.52*glow+1.55*direct+.045*max(ny,0.))*ao
    # A little atmospheric depth. No screen-space vignette.
    haze=min(.12,t*.0025)
    r=baseR*light+.017*glow;green=baseG*light+.026*glow;b=baseB*light+.042*glow
    return min(1.,math.sqrt(max(0.,r))*(1-haze)+.58*haze),min(1.,math.sqrt(max(0.,green))*(1-haze)+.52*haze),min(1.,math.sqrt(max(0.,b))*(1-haze)+.45*haze)

@njit(parallel=True,fastmath=True)
def render(g,w,h,z):
    out=np.empty((h,w,3),np.uint8)
    ox=path(z);oy=-.92+.13*math.sin(z*.33);oz=z
    yaw=math.atan2(path(z+1.7)-path(z),1.7)*.8
    entrance=max(0.,min(1.,(-12.0-z)/7.0))
    yaw=(1-entrance)*yaw+entrance*math.atan2(path(-11.8)-ox,max(.2,-11.8-z))
    turn=max(0.,min(1.,(z-13.0)/6.5));turn=turn*turn*(3-2*turn)
    yaw=(1-turn)*yaw+turn*(math.pi+math.atan2(ox-path(11.8),max(.1,z-11.8)))
    # Panoramic cylindrical image; display is a cropped view, not a new camera.
    for j in prange(h):
        for i in range(w):
            angle=yaw+(i/(w-1)-.5)*2.45
            lift=.13+.24*math.exp(-((z+5.5)/1.8)**2)+.27*math.exp(-((z-.2)/1.8)**2)+.18*math.exp(-((z-6.5)/1.8)**2)
            vertical=(.5-j/(h-1))*1.65+lift*(1-turn)
            dx=math.sin(angle);dy=vertical;dz=math.cos(angle)
            l=math.sqrt(1+dy*dy)
            r,green,b=ray(g,ox,oy,oz,dx/l,dy/l,dz/l)
            out[j,i,0]=int(255*r);out[j,i,1]=int(255*green);out[j,i,2]=int(255*b)
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--count',type=int,default=97);p.add_argument('--width',type=int,default=1160);p.add_argument('--height',type=int,default=650);p.add_argument('--sample',type=float,nargs='*');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    zs=a.sample if a.sample else np.linspace(-19,20,a.count)
    g=field()
    print("field ready",flush=True)
    for k,z in enumerate(zs):
        im=Image.fromarray(render(g,a.width,a.height,float(z)));im.save(a.output/f'{k:03d}.jpg',quality=91,subsampling=0,optimize=True);print(k,round(float(z),3),flush=True)
