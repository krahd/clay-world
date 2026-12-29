"""De un solo lado: original cloth simulation and silent film renderer."""
import math, subprocess, sys
from pathlib import Path
import cv2
import numpy as np
from numba import njit

cv2.setNumThreads(1)
W,H=640,640
NX,NY=57,37
FPS=8
SUBSTEPS=12
DURATION=56
DT=1/(FPS*SUBSTEPS)
LEFT=np.array([-1.02,-1.2,0.0])
RIGHT=np.array([1.02,-1.2,0.0])

@njit(cache=True)
def step(p,old,edges,lengths,weights,anchors,t):
    for k in range(p.shape[0]):
        if weights[k]>0:
            for a in range(3):
                now=p[k,a]
                p[k,a]+=(now-old[k,a])*.994
                old[k,a]=now
            p[k,1]+=3.2*DT*DT
            # Small disturbance, no cyclical forced motion after release.
            if t<35:
                p[k,2]+=.11*math.sin(.81*t+p[k,0]*2.4+p[k,1]*.7)*DT*DT
    for n in range(16):
        for j in range(len(edges)):
            i,k=edges[j]
            wi,wk=weights[i],weights[k]
            if wi+wk==0: continue
            dx=p[k,0]-p[i,0];dy=p[k,1]-p[i,1];dz=p[k,2]-p[i,2]
            m=math.sqrt(dx*dx+dy*dy+dz*dz)
            if m<1e-10: continue
            s=(m-lengths[j])/m/(wi+wk)
            dx*=s;dy*=s;dz*=s
            p[i,0]+=wi*dx;p[i,1]+=wi*dy;p[i,2]+=wi*dz
            p[k,0]-=wk*dx;p[k,1]-=wk*dy;p[k,2]-=wk*dz
        for i in range(len(anchors)):
            if weights[i]==0:
                p[i]=anchors[i]
        # Keep cloth in front of the wall; camera-facing surface is not a collision object.
        for k in range(p.shape[0]):
            if p[k,2]<-.60: p[k,2]=-.60
    return p

def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)

def setup():
    u,v=np.meshgrid(np.linspace(0,1,NX),np.linspace(0,1,NY))
    # Start with compressed width, but preserve the natural uncompressed cloth metrics.
    rest=np.stack((2.70*(u-.5),1.75*v,np.zeros_like(u)),axis=-1).reshape(-1,3)
    p=np.stack((2.04*(u-.5),-1.2+1.7*v,.12*np.sin(7*np.pi*u)*np.sin(np.pi*v/2)),axis=-1).reshape(-1,3)
    ed=[];lens=[]
    for j in range(NY):
        for i in range(NX):
            a=j*NX+i
            for di,dj in [(1,0),(0,1),(1,1),(-1,1),(2,0),(0,2)]:
                if 0<=i+di<NX and j+dj<NY:
                    b=(j+dj)*NX+i+di
                    ed.append((a,b));lens.append(np.linalg.norm(rest[a]-rest[b]))
    weights=np.ones(len(p));weights[[0,1,NX-2,NX-1]]=0
    anchors=p.copy();anchors[0]=LEFT;anchors[1]=LEFT+[.046,0,0];anchors[NX-1]=RIGHT;anchors[NX-2]=RIGHT+[-.046,0,0]
    faces=[];colors=[]
    rng=np.random.default_rng(10)
    for j in range(NY-1):
        for i in range(NX-1):
            a=j*NX+i; faces.append((a,a+1,a+1+NX,a+NX))
            # An off-centre indigo band, with a broken, narrower companion.
            y=(j+.5)/(NY-1)
            if .57<y<.68: c=np.array([53.,74.,85.])
            elif .72<y<.75: c=np.array([91.,103.,107.])
            elif y>.97: c=np.array([155.,145.,124.])
            else: c=np.array([203.,193.,170.])
            c=c*(1+rng.normal(0,.018)+.012*((i+j)%2));colors.append(c)
    return p,np.array(ed),np.array(lens),weights,anchors,np.array(faces),np.array(colors)

def project(p):
    # Camera at z=7; gentle perspective, a single immobile view.
    z=p[:,2]; q=7/(7-z)
    return np.stack((W*.5+(p[:,0]+.18)*q*117,H*.44+(p[:,1]-.30)*q*117),axis=-1)

def make_background():
    yy,xx=np.mgrid[:H,:W]
    rad=((xx-W*.39)/(W*.75))**2+((yy-H*.30)/(H*.83))**2
    level=37+19*np.exp(-2*rad)-8*yy/H
    grain=np.random.default_rng(17).normal(0,.6,(H,W))
    return np.clip(np.stack((level+3+grain,level+grain,level-3+grain),axis=-1),0,255).astype(np.uint8)

BG=make_background()

@njit(cache=True)
def raster(im,pts,z,uv,shade,faces):
    depth=np.full((H,W),-1e5,np.float32)
    for face in faces:
        for tri in range(2):
            i=face[0];j=face[1+tri];k=face[2+tri]
            ax,ay=pts[i];bx,by=pts[j];cx,cy=pts[k]
            den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
            if abs(den)<1e-7: continue
            xmin=max(0,int(math.floor(min(ax,bx,cx))));xmax=min(W-1,int(math.ceil(max(ax,bx,cx))))
            ymin=max(0,int(math.floor(min(ay,by,cy))));ymax=min(H-1,int(math.ceil(max(ay,by,cy))))
            for y in range(ymin,ymax+1):
                for x in range(xmin,xmax+1):
                    a=((by-cy)*(x+.5-cx)+(cx-bx)*(y+.5-cy))/den
                    b=((cy-ay)*(x+.5-cx)+(ax-cx)*(y+.5-cy))/den
                    c=1-a-b
                    if min(a,b,c)<-1e-7: continue
                    zz=a*z[i]+b*z[j]+c*z[k]
                    if zz<depth[y,x]:continue
                    depth[y,x]=zz
                    u=a*uv[i,0]+b*uv[j,0]+c*uv[k,0];v=a*uv[i,1]+b*uv[j,1]+c*uv[k,1]
                    l=a*shade[i]+b*shade[j]+c*shade[k]
                    if .57<v<.68: r,g,bb=53.,74.,85.
                    elif .72<v<.748: r,g,bb=91.,103.,107.
                    elif v>.975: r,g,bb=155.,145.,124.
                    else:r,g,bb=203.,193.,170.
                    # Warp and weft visible where projection allows; low amplitude prevents visual aliasing.
                    weave=1+.019*math.sin(2*math.pi*(u*103+v*67))+.014*math.cos(2*math.pi*(u*103-v*67))
                    im[y,x,0]=min(255,max(0,r*l*weave+4*(1-l)))
                    im[y,x,1]=min(255,max(0,g*l*weave+5*(1-l)))
                    im[y,x,2]=min(255,max(0,bb*l*weave+7*(1-l)))
    return im

UV=np.stack(np.meshgrid(np.linspace(0,1,NX),np.linspace(0,1,NY)),axis=-1).reshape(-1,2)

def render(p,faces,colors,anchors,released):
    im=BG.copy()
    sh=p.copy();gap=p[:,2]+.67;sh[:,0]+=.37*gap;sh[:,1]+=.28*gap;sh[:,2]=-.67
    sp=np.round(project(sh)).astype(np.int32)
    mask=np.zeros((H,W),np.uint8)
    for f in faces: cv2.fillConvexPoly(mask,sp[f],255)
    mask=cv2.GaussianBlur(mask,(0,0),7).astype(np.float32)/255
    im=np.uint8(im.astype(np.float32)*(1-.28*mask[:,:,None]))
    grid=p.reshape(NY,NX,3)
    dx=np.gradient(grid,axis=1);dy=np.gradient(grid,axis=0)
    normals=np.cross(dx,dy).reshape(-1,3)
    normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-8)
    normals*=np.where(normals[:,2]<0,-1,1)[:,None]
    light=np.array([-.46,-.37,.807]);light/=np.linalg.norm(light)
    shade=.30+.78*np.maximum(0,normals@light)
    im=raster(im,project(p),p[:,2],UV,shade,faces)
    # Thin suspended steel cords. The right cord remains when the fabric slips free.
    for pin in (anchors[0],anchors[NX-1]):
        xy=project(np.array([pin]))[0].round().astype(int)
        x,y=map(int,xy); cv2.line(im,(x,0),(x,y),(91,87,79),1,cv2.LINE_AA)
        cv2.circle(im,(x,y),3,(75,73,68),-1,cv2.LINE_AA)
        cv2.circle(im,(x-1,y-1),1,(155,149,137),-1,cv2.LINE_AA)
    return im

def main(outdir):
    outdir=Path(outdir);outdir.mkdir(parents=True,exist_ok=True)
    p,ed,lens,weights,anchors,faces,colors=setup();old=p.copy()
    # Four seconds of invisible settling before the opening frame.
    for i in range(4*FPS*SUBSTEPS): step(p,old,ed,lens,weights,anchors,-4+i*DT)
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-threads','2',str(outdir/'film.mp4')]
    enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    release=False
    for f in range(DURATION*FPS):
        t=f/FPS
        for k in range(SUBSTEPS):
            s=t+k*DT
            a=smooth((s-9)/15)
            b=smooth((s-26)/7)
            anchors[NX-1]=RIGHT+[-.60*a+.15*b,.25*a+.07*b,.28*a]
            anchors[NX-2]=anchors[NX-1]+[-.046,0,0]
            if s>=35 and not release:
                weights[NX-2:NX]=1;release=True
            step(p,old,ed,lens,weights,anchors,s)
        if not np.isfinite(p).all(): raise RuntimeError('nonfinite simulation')
        im=render(p,faces,colors,anchors,release)
        enc.stdin.write(im.tobytes())
        if f in [0,18*FPS,34*FPS,39*FPS,48*FPS,(DURATION-1)*FPS]:
            cv2.imwrite(str(outdir/f'frame-{int(t):02}.png'),cv2.cvtColor(im,cv2.COLOR_RGB2BGR))
        if f%240==0: print(f,flush=True)
    enc.stdin.close()
    if enc.wait()!=0: raise RuntimeError('encoder failed')

if __name__=='__main__': main(sys.argv[1])
